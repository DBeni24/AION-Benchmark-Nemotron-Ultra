import csv
import io


def to_csv(summary):
    if not isinstance(summary, dict):
        raise ValueError("summary must be a dict")
    
    output = io.StringIO(newline='')
    writer = csv.writer(output, quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
    
    writer.writerow(['provider', 'gross_huf'])
    
    for provider in sorted(summary.keys()):
        gross = summary[provider]
        writer.writerow([provider, f"{gross:.2f}"])
    
    return output.getvalue()