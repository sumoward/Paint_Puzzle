# Code review

| Finding | Change |
| --- | --- |
| The solver built and sorted all 2^N assignments even when all-glossy worked. Large inputs could exhaust memory. | Replaced enumeration with linear-time propagation of forced matte choices, checked against brute force on all two-color puzzles. |
| Parsing discarded the last character of each customer line, losing data if the final line had no newline. It also accepted out-of-range and duplicate pairs, omitted several constraint checks, and silently imposed an undocumented 3,000-preference limit. | Validate records and preference constraints, accept a final line without a newline, and remove the undocumented limit. |
| Malformed input could fail silently with a successful exit status; unreadable files printed to standard output. | Use argparse for usage and send input errors to standard error with a nonzero exit status. Valid output keeps its original format. |
| Tests depended on the working directory and lacked automated checks; setup instructions lived under `src/`, and editor-specific files were tracked. | Documented usage at the root, added pytest regressions and lint/test CI, and removed stale editor metadata. |

The runtime uses only the standard library and reads the supplied local file;
the main security concern in the old implementation was predictable resource
exhaustion from exponential enumeration, not code execution. The new solver
still needs memory proportional to the input and the requested output.
