import sys
import m5
from m5.objects import (
    Root, TimingSimpleCPU, SrcClockDomain, VoltageDomain, System,
    SEWorkload, Process
)
from m5 import simulate, instantiate
from cache_config import CacheHierarchy, debug_print

if len(sys.argv) != 2:
    print("Usage: run_experiment.py <configuration>")
    sys.exit(1)

config_name = sys.argv[1]
debug_print(f"Running experiment with configuration: {config_name}")

system = System()
system.clk_domain = SrcClockDomain(clock='1GHz', voltage_domain=VoltageDomain())
system.mem_mode = 'timing'
debug_print("System clock domain set to 1GHz")

system.cpu = TimingSimpleCPU()
system.cpu.createInterruptController()
debug_print("Created TimingSimpleCPU and associated interrupt controller")

CacheHierarchy(system, config_name)

CacheHierarchy.add_memory(system)
system.system_port = system.membus.cpu_side_ports

if system.cpu.interrupts:
    system.cpu.interrupts[0].pio = system.membus.mem_side_ports
    system.cpu.interrupts[0].int_requestor = system.membus.cpu_side_ports
    debug_print("Connected CPU interrupt controller to memory bus")

workload_binary = '/home/davis/gem5/tests/test-progs/loop_workload'
system.workload = SEWorkload.init_compatible(workload_binary)
process = Process()
process.cmd = [workload_binary]
system.cpu.workload = process
system.cpu.createThreads()
debug_print("Assigned workload and created CPU threads")

system.cpu.max_insts_any_thread = 1000000
debug_print("Set CPU to run for 1,000,000 instructions")

root = Root(full_system=False, system=system)
instantiate()
debug_print("System instantiated successfully")

m5.stats.reset()
try:
    exit_event = simulate()
    debug_print(f"Exiting @ tick {m5.curTick()} because {exit_event.getCause()}")
except Exception as e:
    debug_print("Error during simulation:", str(e))

m5.stats.dump()
