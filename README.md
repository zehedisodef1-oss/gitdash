# 📊 gitdash

> Beautiful GitHub repo analytics right in your terminal

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/zehedisode/gitdash?style=social)](https://github.com/zehedisode/gitdash)

![gitdash demo](https://via.placeholder.com/800x500/1a1a2e/00d4ff?text=gitdash+demo+screenshot)

## ✨ Features

- ⭐ **Star count & trend** — Track stars gained in the last 7 and 30 days
- 🍴 **Fork count** — See repository fork statistics
- 🐛 **Open issues** — Current issue count at a glance
- 📝 **Recent commits** — Latest 10 commits with authors
- 👥 **Top contributors** — See who's driving the project
- 📊 **Language breakdown** — Visual bar chart of languages used
- 📈 **Commit frequency** — Average commits per day over 4 weeks
- 📦 **Releases** — Latest release tags and dates
- ⚔️ **Repo comparison** — Compare two repos side-by-side
- 📤 **JSON export** — Export all stats to a JSON file
- 🎨 **Rich terminal UI** — Colorful, beautiful output powered by [Rich](https://github.com/Textualize/rich)

## 🚀 Installation

```bash
# Install from source
git clone https://github.com/zehedisode/gitdash.git
cd gitdash
pip install .

# Or install directly with pip
pip install git+https://github.com/zehedisode/gitdash.git
```

## 📖 Usage

### Basic Usage

```bash
# View dashboard for any public repo
gitdash owner/repo

# Examples
gitdash textualize/rich
gitdash fastapi/fastapi
gitdash python/cpython
```

### Compare Repos

```bash
# Compare two repositories side-by-side
gitdash fastapi/fastapi --compare flask/flask
```

### Export to JSON

```bash
# Export stats to a JSON file
gitdash owner/repo --export stats.json
```

### Authentication (Optional)

gitdash works without authentication using GitHub's public API (rate limited to 60 requests/hour).

For higher rate limits, set a GitHub token:

```bash
export GITHUB_TOKEN=ghp_your_token_here
gitdash owner/repo
```

You can create a personal access token at [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens).

## 🖥️ Example Output

```
────────────────── 📊  textualize/rich ──────────────────

┌─── Overview ────────────────────────────────────────┐
│  ⭐  Stars          50,234                           │
│  🍴  Forks          3,821                            │
│  🐛  Open Issues    128                              │
│  👀  Watchers       412                              │
│  📐  License        MIT                              │
│  🏷️  Default Branch  main                            │
│  📅  Created        2019-07-13                       │
│  🔄  Last Push      2025-05-01                      │
└──────────────────────────────────────────────────────┘

┌─── ⭐ Star Trend ───────────────────────────────────┐
│  Last 7 days:  +234 stars                            │
│  Last 30 days: +1,023 stars                          │
│  Total:        50,234                                │
└──────────────────────────────────────────────────────┘

┌─── 📊 Languages ────────────────────────────────────┐
│  Python             ██████████████████  95.2%        │
│  Rich               ███                3.1%          │
│  MDX                █                  1.7%          │
└──────────────────────────────────────────────────────┘
```

## 🛠️ Requirements

- Python 3.10+
- Internet connection (for GitHub API)

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

Made with ❤️ by [zehedisode](https://github.com/zehedisode)
