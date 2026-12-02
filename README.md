# Tige plugins

Install GitHub Copilot, Material Icons and Tige Themes from **Settings → Plugins → Marketplace** in a Tige desktop build with online Marketplace support. Select a plugin and click **Install**. Tige Themes includes eight GoLand-inspired palettes and the original VS Code Dark Inspired theme. In builds with the status-bar theme picker, click the current theme at the bottom of the project window to switch. Existing VS Code Dark Inspired users can choose **Update** to get the entire pack. GitHub Copilot requires a trusted project and a GitHub account with Copilot access.

A Tige desktop build with language server plugins also offers Tailwind CSS, ESLint, and other optional language support in **Marketplace**. Open a trusted project to install them. After installing a plugin, use its **Language Servers** link to install or configure its executable when needed. The [language server catalog](https://erickaito153.github.io/tige-plugins/language-servers.json) lists these packages.

The [catalog JSON](https://raw.githubusercontent.com/erickaito153/tige-plugins/main/docs/index.json) is the source published by GitHub Pages. Tige requests Pages first and uses this GitHub-hosted copy when Pages cannot serve the catalog over verified HTTPS. [GitHub Releases](https://github.com/erickaito153/tige-plugins/releases) hosts versioned plugin ZIPs. Each catalog entry includes the plugin manifest, the download URL and the SHA-256 of the ZIP. For older Tige builds, extract the ZIP and select its folder with **Install Plugin from Disk**.

Tige builds with formatter plugin support also offer **Prettier** in Marketplace. The plugin includes a fallback Prettier runtime for trusted projects. Open **Configure Prettier** in the plugin details to manage formatting preferences. [Formatter catalog](https://erickaito153.github.io/tige-plugins/formatters.json)

## Publishing a catalog revision

Run the following from this repository using Python 3.11 or newer. Replace the example paths with the source folders for all plugins to be included. Use a new tag for each catalog revision and increment the version of each changed plugin.

```sh
python3 package.py --tag catalog-v2 --assets /tmp/tige-plugin-zips \
  ../tige-ide/custom-plugins/github-copilot \
  ../tige-ide/custom-plugins/tige-material-icons \
  ../tige-ide/custom-plugins/tige-theme
```

Publish the generated ZIPs on a release with the matching tag. Then publish the generated `docs/index.json` on `main` so readers can fetch every listed asset. GitHub Pages serves the `docs` folder. Keep earlier releases available for downloads by version.

For a language server catalog revision, run the packager in a temporary checkout with only the optional language server sources. Use its generated `docs/index.json` as `docs/language-servers.json` and keep the general catalog in `docs/index.json`. Include the project’s `LICENSE` and `NOTICE` with each source package before packaging.

Each package includes its distribution notices. A root `icon.svg` is included in the ZIP and shown in the catalog preview.
