JSON to CSV converter
=====================

Small script `json_to_csv.py` that extracts selected fields from a nested JSON file and writes them to CSV.

Usage examples
--------------

Run:

```bash
python json_to_csv.py --path "data.objects.nodes" --fields "id,name,objectType,cluster.name" "sample.json" "output.csv"
```

To extract nested properties in lists, use dot notation, e.g. `filesets.nodes.name`.
