"""Cross-attention whose keys and values read separately gained subject tokens (TGS-2K).

For each step the sampler builds the subject token at the key gain and at the
value gain, and passes the value copy to the U-Net as the cross_attention_kwargs
entry ``value_hidden_states``. Key gains set where the token attends and value
gains set what it injects. Within one cross-attention layer the output is
exactly affine in the value gain, while the key gain acts through the softmax.
"""
import weakref
from torch.nn import functional as F

VALUES = "value_hidden_states"
_LAYERS = weakref.WeakKeyDictionary()


class SplitKeyValueProcessor:
    """Wraps a diffusers attention processor.

    Self-attention and calls without value_hidden_states run the wrapped
    processor unchanged. Diffusers forwards cross_attention_kwargs to every
    attention layer, so every layer is wrapped to accept the extra argument.
    """

    def __init__(self, base):
        self.base = base

    def __call__(self, attn, hidden_states, encoder_hidden_states=None, attention_mask=None,
                 temb=None, value_hidden_states=None, **kwargs):
        if value_hidden_states is None or encoder_hidden_states is None:
            return self.base(attn, hidden_states, encoder_hidden_states=encoder_hidden_states,
                             attention_mask=attention_mask, temb=temb, **kwargs)
        return split_attention(attn, hidden_states, encoder_hidden_states, value_hidden_states,
                               attention_mask, temb)


def split_attention(attn, hidden_states, keys, values, attention_mask=None, temb=None):
    """Diffusers' AttnProcessor2_0 with keys and values projected from different contexts.

    With equal contexts this repeats AttnProcessor2_0's operations in order, so
    the result matches the wrapped processor exactly.
    """
    if keys.shape != values.shape:
        raise ValueError("Key and value contexts must have the same shape")
    residual = hidden_states
    if attn.spatial_norm is not None:
        hidden_states = attn.spatial_norm(hidden_states, temb)
    input_ndim = hidden_states.ndim
    if input_ndim == 4:
        batch, channel, height, width = hidden_states.shape
        hidden_states = hidden_states.view(batch, channel, height * width).transpose(1, 2)
    batch, length, _ = keys.shape
    if attention_mask is not None:
        attention_mask = attn.prepare_attention_mask(attention_mask, length, batch)
        attention_mask = attention_mask.view(batch, attn.heads, -1, attention_mask.shape[-1])
    if attn.group_norm is not None:
        hidden_states = attn.group_norm(hidden_states.transpose(1, 2)).transpose(1, 2)
    query = attn.to_q(hidden_states)
    if attn.norm_cross:
        keys = attn.norm_encoder_hidden_states(keys)
        values = attn.norm_encoder_hidden_states(values)
    key = attn.to_k(keys)
    value = attn.to_v(values)
    head_dim = key.shape[-1] // attn.heads
    query = query.view(batch, -1, attn.heads, head_dim).transpose(1, 2)
    key = key.view(batch, -1, attn.heads, head_dim).transpose(1, 2)
    value = value.view(batch, -1, attn.heads, head_dim).transpose(1, 2)
    if attn.norm_q is not None:
        query = attn.norm_q(query)
    if attn.norm_k is not None:
        key = attn.norm_k(key)
    hidden_states = F.scaled_dot_product_attention(query, key, value, attn_mask=attention_mask,
                                                   dropout_p=0.0, is_causal=False)
    hidden_states = hidden_states.transpose(1, 2).reshape(batch, -1, attn.heads * head_dim)
    hidden_states = hidden_states.to(query.dtype)
    hidden_states = attn.to_out[0](hidden_states)
    hidden_states = attn.to_out[1](hidden_states)
    if input_ndim == 4:
        hidden_states = hidden_states.transpose(-1, -2).reshape(batch, channel, height, width)
    if attn.residual_connection:
        hidden_states = hidden_states + residual
    return hidden_states / attn.rescale_output_factor


def enable_split_key_value(unet):
    """Wrap every attention processor of a diffusers model once. Safe to repeat."""
    unet.set_attn_processor({name: p if isinstance(p, SplitKeyValueProcessor) else SplitKeyValueProcessor(p)
                             for name, p in unet.attn_processors.items()})
    return unet


def split_key_value_enabled(unet):
    """Cheap enough to call per sample: the attention layers are found once per model."""
    layers = _LAYERS.get(unet)
    if layers is None:
        layers = _LAYERS[unet] = [m for m in unet.modules() if hasattr(m, "get_processor")]
    return all(isinstance(m.get_processor(), SplitKeyValueProcessor) for m in layers)
