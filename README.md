# My first fuzzing with AFL++

I am learning fuzzing. These are notes from my first session, using GitHub Codespaces and the AFL++ Docker image.

## 1. A toy program with a planted bug
`t.c` crashes only when the input starts with `bug!`. I gave AFL++ the input `aaaa` and it found `bug!` in a few seconds.

## 2. A longer secret
With a fifth letter (`bug!x`) it took a bit over a minute. Each nested `if` is new code, so AFL++ solves the secret one step at a time.

## 3. A real program: Xpdf 3.02
I built it with AFL++ and started fuzzing `pdftotext`. No crash found yet.

## Next
- Run Xpdf longer and analyse any crash
- Check all letters in one `if` and see how AFL++ struggles
