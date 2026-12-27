# The Social Network
[![es](https://img.shields.io/badge/lang-es-red.svg)](/README-ES.md)

This repository holds a two-part homework assignment from the subject _Estructuras de Datos y Algoritmos_ (Data Structures and Algorithms) of Computer Science at the University of Valladolid. The main purpose was to find out how efficient data structures could heavily improve performance.

Its design is based on a _social network_, in the sense that there are multiple users, with multiple (bidirectional) connections with each other. The objective of this program is to identify connected components, which are groups of users connected (directly, or via another user) with each other. The following image shows 15 users forming 4 connected components:

![Connected components](/readme-files/grumos1.jpg "Connected components")

The social network tries to keep users as connected as possible with the rest of the platform. In other words, we are looking to have as many users as possible on the same connected component.
With this in mind, the program takes in a percentage marking how many users you want to be on the largest connected component, and calculates the least amount of connections needed to make it.

The picture below shows the example of the previous image when the percentage is fixed at 85%. The 3 biggest connected components are joined, making the largest connected component hold 87% of the users.

![Connected components 2](/readme-files/grumos2.jpg "Connected components 2")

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
The optimized algorithm streams the pairs and groups users by their final
roots. The baseline keeps the pairs for repeated scans.
