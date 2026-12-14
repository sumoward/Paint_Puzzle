# AI Lessons Learned — Paint Puzzle

This page captures what I learned while building, modernizing, and testing **Paint_Puzzle** with AI coding tools.

## Key Takeaways

- Specifying the exact optimization invariant (satisfy every customer with the minimum number of matte finishes) let AI generate focused edge-case tests, including unsatisfiable inputs.
- Preserving exact CLI input paths and validating malformed input files turned a puzzle script into a clean command-line tool.
- Sticking to the Python standard library kept the solver portable and fast to run anywhere.

## Workflow Notes

- I keep verification automated (unit tests, linters, or offline checks) so AI-assisted changes are validated objectively rather than by eye.
- I review security-sensitive paths—credentials, proxy headers, serialization, and file I/O—explicitly before publishing a repository.
