# Contributing to inflect

Thanks for helping! inflect is BinX's package for words: plurals and singulars, names in `snake_case` and its cousins, tables, slugs and plain ASCII.

## Reporting a problem or an idea

Questions and open-ended ideas go to the [discussions board](https://github.com/orgs/binx-lang/discussions), shared by every BinX repository. For a bug or a concrete change, use the issue forms: they ask for what's needed to act on it (the word or name, what inflect answers, what you expected, `binx --version`). Search the issues first; it may already be there. A security problem (a crash or a hang on hostile input) goes to GitHub's private [Report a vulnerability](https://github.com/binx-packages/inflect/security/advisories/new) form, never a public issue.

## Pull requests

Every change comes with a test, and `./test.sh` passes: it runs the tests and requires every line of the package to run. Format with `binx fmt`, and say what changed in the README. A change that touches speed comes with `binx bench` numbers before and after.

### A wrong word

Add a line to its language's `words.txt`, like `languages/pt/words.txt`, or to its region's when only the region says it that way (`languages/pt/pt_pt/words.txt`). Then:

```sh
binx run tools/language.bx try pt "the word"
binx run tools/language.bx make
./test.sh
```

The tests check every line of the lists by themselves. When a word has two plurals, the one most dictionaries put first is written, and the other goes after it on the same line. Never copy a list whose license doesn't allow it: say in the pull request where a word comes from.

### A new language

A language comes in when it's right: its endings, its irregular words, its compounds and its ordinals, written by someone who speaks it. `binx run tools/language.bx new ro Romanian` makes the files, `new fr-CA "Canadian French" --only words` those of a region, and the README's [A new language in the package](README.md#a-new-language-in-the-package) goes through the rest. A name is the whole English one, because its function comes from it: Haitian Creole is `inflect.haitian_creole()`. When two would make the same function, `make` stops and says which. Add its tests too, in `tests/languages/`: `es_test.bx` is a good start.

Never edit `made/`, nor the line of `inflect.bx` that starts with `export made.speaking`: `make` writes both. When a merge conflicts there, take either side (`git checkout --theirs made`) and run `binx run tools/language.bx make`.

For anything bigger than a fix, open an issue first. One pull request per change.

Everything else (how to behave, what makes a good change) is in the [BinX contributing guide](https://github.com/binx-lang/compiler/blob/main/CONTRIBUTING.md).

## License of contributions

This repository is licensed under the [Apache License, Version 2.0](LICENSE). By sending a pull request, you agree that your contribution is licensed the same way (section 5 of the license), including its patent grant. Only send code you wrote yourself, or code whose license allows it.
