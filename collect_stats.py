import os
import csv

stats_file_path = "/home/davis/gem5/configs/my_experiments/m5out/stats.txt"
csv_output_path = "/home/davis/gem5_stats.csv"  

metrics_to_extract = [
    ("simSeconds", "Simulation Time (s)"),
    ("system.cpu.cpi", "CPU Cycles Per Instruction (CPI)"),
    ("system.cpu.ipc", "CPU Instructions Per Cycle (IPC)"),

    ("system.dcache.overallMissRate::total", "L1 Data Cache Overall Miss Rate"),
    ("system.dcache.overallHits::total", "L1 Data Cache Overall Hits"),
    ("system.dcache.overallMisses::total", "L1 Data Cache Overall Misses"),
    ("system.dcache.demandAvgMissLatency::total", "L1 Data Cache Avg Miss Latency (ticks)"),

    ("system.icache.overallMissRate::total", "L1 Instruction Cache Overall Miss Rate"),
    ("system.icache.overallHits::total", "L1 Instruction Cache Overall Hits"),
    ("system.icache.overallMisses::total", "L1 Instruction Cache Overall Misses"),
    ("system.icache.demandAvgMissLatency::total", "L1 Instruction Cache Avg Miss Latency (ticks)"),

    ("system.victim_cache.overallMissRate::total", "Victim Cache Overall Miss Rate"),
    ("system.victim_cache.overallHits::total", "Victim Cache Overall Hits"),
    ("system.victim_cache.overallMisses::total", "Victim Cache Overall Misses"),
    ("system.victim_cache.demandAvgMissLatency::total", "Victim Cache Avg Miss Latency (ticks)"),

    ("system.miss_cache.overallMissRate::total", "Miss Cache Overall Miss Rate"),
    ("system.miss_cache.overallHits::total", "Miss Cache Overall Hits"),
    ("system.miss_cache.overallMisses::total", "Miss Cache Overall Misses"),
    ("system.miss_cache.demandAvgMissLatency::total", "Miss Cache Avg Miss Latency (ticks)"),

    ("system.dcache.prefetcher.num_hwpf_hits", "Prefetcher Hits"),
    ("system.dcache.prefetcher.num_hwpf_misses", "Prefetcher Misses"),
    ("system.dcache.prefetcher.accuracy", "Prefetcher Accuracy"),
    ("system.dcache.prefetcher.coverage", "Prefetcher Coverage"),

    ("system.mem_ctrl.bytesRead::total", "Total Bytes Read from Memory"),
    ("system.mem_ctrl.bytesWritten::total", "Total Bytes Written to Memory"),
    ("system.mem_ctrl.bwTotal::total", "Total Memory Bandwidth Usage (bytes/s)"),
]

def parse_stats_file(stats_file, metrics):
    extracted_stats = {}
    metrics_dict = dict(metrics)
    metrics_set = set(metrics_dict.keys())
    try:
        with open(stats_file, "r") as f:
            for line in f:
                # Skip empty lines or comments
                if not line.strip() or line.startswith('#') or line.startswith('----------'):
                    continue
                tokens = line.strip().split()
                if len(tokens) >= 2:
                    metric_name = tokens[0]
                    if metric_name in metrics_set:
                        value = tokens[1]
                        extracted_stats[metric_name] = value
    except FileNotFoundError:
        print(f"Error: {stats_file} not found.")
    return extracted_stats

def write_stats_to_csv(stats, csv_file, configuration_name):
    existing_data = {}
    if os.path.isfile(csv_file):
        with open(csv_file, mode="r") as readfile:
            reader = csv.reader(readfile)
            headers = next(reader)
            for row in reader:
                if row:
                    metric_key = row[0]
                    existing_data[metric_key] = row
    else:
        headers = ["Metric", "Description"]
    if configuration_name not in headers:
        headers.append(configuration_name)
    for metric_key, description in metrics_to_extract:
        if metric_key in existing_data:
            row = existing_data[metric_key]
        else:
            row = [metric_key, description] + [""] * (len(headers) - 2)
        index = headers.index(configuration_name) if configuration_name in headers else len(headers) - 1
        if len(row) < len(headers):
            row += [""] * (len(headers) - len(row))
        value = stats.get(metric_key, "N/A")
        if value != "N/A":
            try:
                if '.' in value:
                    value = f"{float(value):,.6f}"
                else:
                    value = f"{int(value):,}"
            except ValueError:
                pass  
        row[index] = value
        existing_data[metric_key] = row
    try:
        with open(csv_file, mode="w", newline="") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(headers)
            for metric_key, _ in metrics_to_extract:
                row = existing_data.get(metric_key)
                if row:
                    writer.writerow(row)
            print(f"Stats written to {csv_file} under configuration '{configuration_name}'")
    except Exception as e:
        print(f"Error writing to CSV: {e}")

if __name__ == "__main__":
    configuration_name = input("Enter configuration name: ").strip()
    if not configuration_name:
        print("Error: Configuration name cannot be empty.")
        exit(1)

    print(f"Parsing stats file: {stats_file_path}")
    stats = parse_stats_file(stats_file_path, metrics_to_extract)
    if stats:
        print(f"Writing stats to CSV: {csv_output_path}")
        write_stats_to_csv(stats, csv_output_path, configuration_name)
    else:
        print("No stats extracted.")


