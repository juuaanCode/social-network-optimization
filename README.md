# The Social Network

What is the smallest number of new friendships needed to put a target
percentage of users in one connected component? Each friendship is an
undirected edge. Users belong to the same component if a path connects them.

Juan González Arranz developed this project as a two-part assignment for
_Estructuras de Datos y Algoritmos_ (Data Structures and Algorithms) in
Computer Science at the University of Valladolid.

## Worked example

![Four components of sizes 6, 4, 3 and 2](readme-files/connected-components.jpg)

*Figure 1. The 15 users form four components. The largest contains user 3.*

An 85% target requires rounding 12.75 up to 13 users. One new edge can
join at most 6 + 4 = 10 users. Two suffice because 6 + 4 + 3 = 13,
or about 86.7% of the network.

![New edges from 32 to 43 and from 3 to 18](readme-files/joined-components.jpg)

*Figure 2. The red edges join the three largest components. Users 11 and
21 remain separate from the other 13.*

The drawing shows one optimal solution. The CLI uses the smallest ID in
each component and joins them in order, so it proposes `3 6` and `6 10`
for the same graph.

## Run the program

The package replaces the interactive scripts `optimized.py` and
`original_unoptimized.py`. Use Python 3.12 or later (tested on 3.12 and 3.13).
The algorithms use only the standard library. The development extra installs
pytest and Ruff.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
python -m social_network testfiles/test100.txt --target 85 --output extra.txt
python -m social_network testfiles/test100.txt --target 85 --extra-edges extra.txt
python -m social_network testfiles/test100.txt --target 85 --algorithm baseline
```

The first two lines of a [network file](testfiles/) give the user count and
connection count, respectively. Each remaining line contains two integer user
IDs separated by whitespace. The required target is a percentage from 0 to 100.

The default `--algorithm optimized` uses Union-Find. The iterative `baseline`
scans the edge list for each user and is intended for small graphs.
Both print the number of proposed connections and their endpoints.
Only `--output` writes a file. It replaces its contents with one pair per
line, without a header, ready for `--extra-edges`. An empty result produces
an empty file.

Reusing the generated file in the second CLI call should leave zero
connections to add. To run the regression and style checks:

```bash
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

## Connectivity and isolated users

IDs can be sparse. The header gives no ID range, so a user absent from
all pairs counts as an isolated user whose ID is unknown. To name an
isolated user, include a self-loop such as `77 77` in the connection count
and rows, or supply it in the extra file. Extra pairs can identify previously
unnamed users. The total number of distinct IDs cannot exceed the header count.

The program rounds the requested percentage of users up to a whole user.
An empty network requires zero connections. For a nonempty network even
an unnamed singleton covers a one-user target. If a larger target requires
unnamed users, the program reports the missing IDs instead of guessing them.

With k new edges, one connected component can contain at most k + 1
original components. The largest k + 1 give the greatest possible coverage.
Joining the shortest sufficient prefix in a chain therefore uses the fewest
edges. Ties favor the smallest user ID, which also serves as the endpoint.

## Algorithm costs

Let V count distinct IDs in the input, E count all pairs including extra
edges and duplicates, and C count components with known IDs. Assume
constant-time integer operations and average constant-time hash lookups.

- **Baseline.** An explicit stack drives a depth-first traversal. Each
  user enters the stack once, but finding its neighbors scans all E pairs.
  Including the outer scan, traversal takes O(E + VE) time and O(V + E)
  space including the stored pairs.
- **Union-Find.** Each pair joins two sets by attaching the smaller tree
  to the larger. Root lookups compress paths. A final pass groups IDs by
  root in a dictionary. Together these take O((V + E) α(V)) amortized
  time, where α is the slowly growing inverse Ackermann function.
  Streaming the pairs keeps CLI space at O(V).
- **Shared planning.** Add O(V + C log C) time and O(C) space to either
  method. Finding component minima scans V IDs, sorting orders C groups,
  and building the chain visits each selected group at most twice.

## Connectivity benchmarks

See the [measured results and speedup chart](benchmarks/results.md).
On 100 users, Union-Find saved just 0.1354 ms of component time. On 5,000
users, the median fell from 671.45 ms to 4.79 ms (about 140×), while both
workers peaked at 13.9 MiB. On two million users, Union-Find took 6.58 s
for components and peaked at 532.2 MiB. The baseline timed out on its
first attempt, so there is no speedup estimate for that graph.

On Linux, after the editable install above, run from the repository root
to regenerate both or pass specific files for a smaller comparison.

```bash
python benchmarks/run.py --seed 42 --repeat 3 --timeout 20 > benchmarks/results.md
python benchmarks/run.py testfiles/test100.txt testfiles/test1000.txt
```

The defaults above use the supplied 100, 1,000, 5,000 and 2,000,000-user
graphs in file order. The seed fixes Python's hash seed. No edges are
generated or shuffled. An untimed pass counts parsed pairs and validates
the header, which may warm the filesystem cache. User counts come from
the header. The largest file contains 1,990,898 pairs including its final
line without a newline.

Each run starts a fresh process. Both implementations first read and
materialize the same pairs, then compute components. Wall times exclude
interpreter startup, planning and output. Peak resident memory covers
the whole worker, including Python and the edge list. The optimized CLI
normally streams edges, so these figures describe the common list input.
The recorded Cloud machine had a two-CPU quota and 8 GiB memory limit.

The timeout covers the whole worker in seconds. A timeout skips remaining
repeats for that algorithm on that file. Only complete sets of at least
three runs contribute medians. Bars show baseline median component time
divided by Union-Find median component time, scaled to the largest ratio.
Small timings are sensitive to scheduling and machine load.
