# My first fuzzing with AFL++

I am learning fuzzing and these are my notes from the first session. I used GitHub Codespaces and the AFL++ Docker image.

First I tried a small program, `t.c`. It only crashes when the input starts with `bug!`. I gave AFL++ the input `aaaa` and it found `bug!` in a few seconds.

Then I made the secret longer, `bug!x`. This time it took a bit over a minute. Every nested `if` is new code for AFL++, so it finds the secret one letter at a time.

After that I tried a real program, Xpdf 3.02. I built it with AFL++ and started fuzzing `pdftotext`. No crash yet.

Next I want to run Xpdf for longer and look at any crash I get. I also want to put all the letters in one `if` and see how much harder it is for AFL++.
