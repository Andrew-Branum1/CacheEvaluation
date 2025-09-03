# cache_config.py

from m5.objects import (
    Cache, SystemXBar, AddrRange,
    SimpleMemory, StridePrefetcher
)
from m5.params import *
from m5.proxy import Parent
from m5.objects.ReplacementPolicies import FIFORP

def debug_print(*args):
    print("[DEBUG]", *args)

class L1Cache(Cache):
    response_latency = 1
    mshrs = 4
    tgts_per_mshr = 20

    def __init__(self, size, assoc, prefetcher=None, writeback_clean=False, **kwargs):
        super(L1Cache, self).__init__(**kwargs)
        self.size = size
        self.assoc = assoc
        self.tag_latency = 1
        self.data_latency = 1
        self.writeback_clean = writeback_clean
        self.clusivity = 'mostly_incl'
        if prefetcher:
            self.prefetcher = prefetcher
            debug_print(f"Prefetcher attached to L1Cache: {self.prefetcher}")
        debug_print(f"L1Cache initialized with size = {self.size}, assoc = {self.assoc}, writeback_clean = {self.writeback_clean}")

    def connectCPU(self, cpu_side_port):
        self.cpu_side = cpu_side_port

    def connectMem(self, mem_side_port):
        self.mem_side = mem_side_port

class VictimCache(Cache):
    def __init__(self, size, assoc, **kwargs):
        super(VictimCache, self).__init__(**kwargs)
        self.size = size
        self.assoc = assoc
        self.tag_latency = 1
        self.data_latency = 1
        self.response_latency = 1
        self.mshrs = 4
        self.tgts_per_mshr = 20
        self.replacement_policy = FIFORP()
        self.writeback_clean = True
        self.clusivity = 'mostly_excl'
        debug_print(f"VictimCache initialized with size = {self.size}, assoc = {self.assoc}")

    def connectCaches(self, l1_cache, mem_side_port):
        l1_cache.mem_side = self.cpu_side
        self.mem_side = mem_side_port
        debug_print("Victim cache connected between L1 cache and memory bus.")

class MissCache(Cache):
    def __init__(self, size, assoc, **kwargs):
        super(MissCache, self).__init__(**kwargs)
        self.size = size
        self.assoc = assoc
        self.tag_latency = 1
        self.data_latency = 1
        self.response_latency = 1
        self.mshrs = 4
        self.tgts_per_mshr = 20
        debug_print(f"MissCache initialized with size = {self.size}, assoc = {self.assoc}")

    def connectCaches(self, l1_cache, mem_side_port):
        l1_cache.mem_side = self.cpu_side
        self.mem_side = mem_side_port
        debug_print("Miss cache connected between L1 cache and memory bus.")

class CacheHierarchy:
    def __init__(self, system, config_name):
        debug_print(f"Setting up Cache Hierarchy for configuration: {config_name}")
        system.cache_line_size = 16

        system.membus = SystemXBar(forward_latency=1, response_latency=1)

        if config_name == 'baseline':
            system.icache = L1Cache(size='4kB', assoc=1)
            system.dcache = L1Cache(size='4kB', assoc=1)
            system.icache.connectCPU(system.cpu.icache_port)
            system.dcache.connectCPU(system.cpu.dcache_port)
            system.icache.connectMem(system.membus.cpu_side_ports)
            system.dcache.connectMem(system.membus.cpu_side_ports)
            debug_print("Baseline cache setup complete.")

        elif config_name == 'victim_cache':
            system.icache = L1Cache(size='4kB', assoc=1)
            system.dcache = L1Cache(size='4kB', assoc=1, writeback_clean=True)
            system.victim_cache = VictimCache(size='80B', assoc=5)

            system.victim_cache.connectCaches(system.dcache, system.membus.cpu_side_ports)

            system.icache.connectCPU(system.cpu.icache_port)
            system.icache.connectMem(system.membus.cpu_side_ports)
            system.dcache.connectCPU(system.cpu.dcache_port)
            debug_print("Victim cache setup complete.")

        elif config_name == 'miss_cache':
            system.icache = L1Cache(size='4kB', assoc=1)
            system.dcache = L1Cache(size='4kB', assoc=1)
            system.miss_cache = MissCache(size='80B', assoc=5)

            system.miss_cache.connectCaches(system.dcache, system.membus.cpu_side_ports)

            system.icache.connectCPU(system.cpu.icache_port)
            system.icache.connectMem(system.membus.cpu_side_ports)
            system.dcache.connectCPU(system.cpu.dcache_port)
            debug_print("Miss cache setup complete.")

        elif config_name == 'stream_buffer':
            system.icache = L1Cache(size='4kB', assoc=1)
            prefetcher = StridePrefetcher(degree=8, latency=3)
            system.dcache = L1Cache(size='4kB', assoc=1, prefetcher=prefetcher)

            system.icache.connectCPU(system.cpu.icache_port)
            system.dcache.connectCPU(system.cpu.dcache_port)
            system.icache.connectMem(system.membus.cpu_side_ports)
            system.dcache.connectMem(system.membus.cpu_side_ports)
            debug_print("Stream buffer (StridePrefetcher) attached to dcache.")

        else:
            raise ValueError(f"Unknown configuration: {config_name}")

    @staticmethod
    def add_memory(system):
        system.mem_ctrl = SimpleMemory(
            latency='50ns', range=AddrRange('8192MB')
        )
        system.mem_ctrl.port = system.membus.mem_side_ports
        debug_print("Memory setup complete.")


