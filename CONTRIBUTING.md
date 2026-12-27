# Contributing

For a bug, include your Python version, operating system, command, synthetic CSV and expected JSON. Keep customer data and secrets out of issues and logs.

Start a branch from main, reproduce the problem with a unittest, then make the smallest fix that passes it. Run `python3 -m unittest -v` in the repository root. Update the example output if the interface changes. In your pull request, explain which inputs changed behavior and how you checked them.
