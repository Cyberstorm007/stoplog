# StopLog

Calculate equipment downtime from overlapping maintenance tickets. StopLog clips incidents to a reporting window, merges overlaps for each machine and emits JSON with the merged intervals for audit.

## Try a one-hour shift

Use Python 3.11+ with no dependencies.

```sh
python3 stoplog.py example.csv --start 2026-01-01T09:00Z --end 2026-01-01T10:00Z --asset fan
python3 -m unittest -v
```

The [input](example.csv) contains two 30-minute motor tickets sharing 15 minutes. The [report](report.json) counts 45 minutes of downtime. The pump ticket starts before the window in another time zone. Only 10 minutes fall inside.

| Equipment | Downtime | Availability |
| --- | ---: | ---: |
| motor | 45 minutes | 25% |
| pump | 10 minutes | 83.333333% |
| fan | 0 minutes | 100% |

## Rules and assumptions

Use a UTF-8 CSV with the exact header asset,start,end. Give every timestamp a UTC offset or Z. Times denote half-open intervals. Adjacent incidents merge into one continuous outage. Repeat --asset to include equipment with no tickets. All assets in the file are included, even those with tickets only outside the window.

Availability is the fraction of the full window without a logged outage. Missing reports can overstate availability. Planned and unplanned outages count equally. The input must contain completed intervals. Invalid input exits with code 2. In memory, call summarize(rows, start, end, assets) with triples of strings and a list of equipment names.

## Contribute

A useful extension is a separate operating calendar for each machine. Include tests for shifts spanning midnight. See [contributing](CONTRIBUTING.md). MIT license.


## Find simultaneous downtime

Append `--concurrent 2` to the example. The motor and pump overlap for 600 seconds. Each machine counts once even with duplicate tickets. The calculation respects window clipping and treats touching intervals on different machines as non-overlapping.
