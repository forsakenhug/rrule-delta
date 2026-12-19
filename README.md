# RRULE Delta

Check which recurrence settings disappear after an edit or export. Pass the original `RRULE` and the saved one; the tool reports changed, added and removed parts as JSON without contacting a calendar or modifying a file.

Requires Python 3.10+; no packages to install.

```sh
python rrule_delta.py 'FREQ=WEEKLY;BYDAY=MO,WE,FR;COUNT=30' 'FREQ=WEEKLY;INTERVAL=1'
```

The example flags `BYDAY` and `COUNT` as removed. A reordered rule, a reordered BY-list, or an explicit default `INTERVAL=1` or `WKST=MO` does not count as a change.

- **0**: no detected change in comparable parts.
- **1**: at least one rule part changed.
- **2**: unsupported input.

Compare one unfolded rule value at a time, optionally prefixed with `RRULE:`. This is not a recurrence expander, general validity checker, or semantic-equivalence proof. It ignores the rest of an event, including DTSTART, exceptions and time zones. It can detect data lost in a regression test, not repair a calendar or prove that the UI caused the loss.

Recurrence syntax and defaults: [RFC 5545, §3.3.10](https://www.rfc-editor.org/rfc/rfc5545#section-3.3.10). The example models the weekly-rule case reported in [Simple Mail #109 (G2)](https://github.com/ezpl/simple-mail/issues/109), not a run of Simple Mail itself.

```sh
python -m unittest discover -s tests -v
```
