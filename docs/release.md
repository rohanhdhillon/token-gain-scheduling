# Publish the project on GitHub

To publish the prepared checkout, first commit the changes and push them to GitHub.

```bash
git add -A
git diff --cached --stat
git commit -m "Organize reports and document experiment reproduction"
git push origin main
```

Then open the repository’s **Settings**, scroll to **Danger Zone**, and choose **Change repository visibility → Make public**. This makes the existing Git history public along with the latest code and committed reports. [GitHub visibility instructions](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility)

Confirm public access from a signed-out browser or a terminal with Git credentials disabled:

```bash
GIT_TERMINAL_PROMPT=0 git -c credential.helper= ls-remote https://github.com/rohanhdhillon/fastcomposer-baselines.git HEAD
```

Submit the repository URL once the command returns the commit at `HEAD`. The README is the entry point for a fresh checkout.
