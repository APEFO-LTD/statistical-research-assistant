"""The research validation lab (docs: ``validation/README.md``).

    python tools/lab.py smoke         # a minute: a part of every kind of scenario
    python tools/lab.py regression    # some minutes: all, with the stored reference values
    python tools/lab.py full          # calculates the reference values again (needs R)

A *scenario* is a questionnaire or a data design together with a method and its
options, and what is expected of it: a result, a result with a certain warning,
or a refusal with a certain reason. Scenarios are counted by what is different
about them, never by the number of people, seeds or compared numbers.

Everything here is invented. No published instrument is quoted.
"""
