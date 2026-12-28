# Contributing to inflect

Thanks for helping! inflect is BinX's package for words: plurals and singulars, names in `snake_case` and its cousins, tables, slugs and plain ASCII.

## Reporting a problem or an idea

Questions and open-ended ideas go to the [discussions board](https://github.com/orgs/binx-lang/discussions), shared by every BinX repository. For a bug or a concrete change, use the issue forms: they ask for what's needed to act on it (the word or name, what inflect answers, what you expected, `binx --version`). Search the issues first; it may already be there. A security problem (a crash or a hang on hostile input) goes to GitHub's private [Report a vulnerability](https://github.com/binx-packages/inflect/security/advisories/new) form, never a public issue.

## Pull requests

Every change comes with a test, and `./test.sh` passes: it runs the tests and requires every line of the package to run. Format with `binx fmt`, and say what changed in the README. A change that touches speed comes with `binx bench` numbers before and after.

### A wrong word

Add a line to `languages/words/en.txt` or `languages/words/fr.txt` (the top of each file says how), then:

```sh
python3 -I tools/words.py > languages/words/tables.bx
binx fmt languages/words/tables.bx
./test.sh
```

The tests check every line of the lists by themselves. When a word has two plurals, the one most dictionaries put first is written, and the other goes after it on the same line. Never copy a list whose license doesn't allow it: say in the pull request where a word comes from.

### A new language

A language comes in when it's right: its rules, its irregular words, its compounds and its ordinals, checked by someone who speaks it. Until then, the README shows how a program adds its own.

For anything bigger than a fix, open an issue first. One pull request per change.

Everything else (how to behave, what makes a good change) is in the [BinX contributing guide](https://github.com/binx-lang/compiler/blob/main/CONTRIBUTING.md).

## License of contributions

This repository is licensed under the [Apache License, Version 2.0](LICENSE). By sending a pull request, you agree that your contribution is licensed the same way (section 5 of the license), including its patent grant. Only send code you wrote yourself, or code whose license allows it.
