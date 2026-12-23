# midek

midek checks IP allowlists for overlapping or repeated CIDR blocks: a small Python CLI tool with no dependencies that exits non-zero when it finds any.

Reads every IPv4 and IPv6 address and CIDR block in an allowlist and reports each one that repeats or overlaps an earlier entry.

## Install

Clone `https://github.com/gomyx/midek` and run the tool from that folder. It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.txt
```

Pass several files at once, or `-` to read standard input. To call it from your own code, import `check` from `main.py`: `check(text)` returns a list of `(line, message)` pairs.

## What it checks

- A block that is the same as an earlier one.
- A block or address inside an earlier, larger block, or a block that contains an earlier one.
- IPv4 and IPv6 are both read; text after `#` is ignored.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.txt` file in this repository prints:

- `sample.txt:3: 10.0.4.0/24 is inside 10.0.0.0/16 from line 2`
- `sample.txt:5: 192.168.1.0/28 contains 192.168.1.10 from line 4`
- `sample.txt:6: 10.0.0.0/16 repeats 10.0.0.0/16 from line 2`

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when midek finds overlapping or repeated CIDR blocks in your IP allowlists, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. midek only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Overlapping entries make an allowlist harder to review and to shrink later. Removing one of two overlapping entries may leave access open through the other. Entries are compared as networks, so 10.0.0.0/16 and 10.0.4.0/24 overlap even though the text differs. A single address is treated as a /32 or /128 network.

## Limitations

It reads addresses from plain text and does not expand host names.

## License

MIT. See [LICENSE](LICENSE).
