# Performance Profiling & Optimization Report

This document explains how the Bank Settlement engine was optimized to handle over 2.3 million records more efficiently.

## 1. Finding the Bottlenecks

I used the `cProfile` tool to see which parts of the code took the most time. The results showed that **90% of the runtime** was spent in the "Hotpath": reading XML data and creating Python objects.

### Baseline Metrics
- **Runtime:** 49.7 Seconds
- **Function Calls:** 84.5 Million
- **Main Issues:** - The standard XML library was slow at searching for tags.
    - Constant calls to internal methods (like Enums and properties) added up.
    - Standard Python objects used too much memory and were slow to access.



## 2. Optimization Phase 1: Data Model Efficiency

The first step was to reduce the "cost" of creating 2.3 million objects.

### Changes:
- **Implemented `__slots__`**: This tells Python to use a fixed array instead of a dynamic dictionary to store data. It makes looking up attributes faster and uses less memory.
- **Removed Method Overhead**: I moved the `signed_quantity` calculation directly into the XML reader. This allowed the system to read a simple value instead of running a separate function millions of times.

### Metrics after Phase 1:
- **Runtime:** 44.7 Seconds
- **Function Calls:** 72.9 Million



## 3. Optimization Phase 2: High-Speed Parsing

The second step addressed the biggest delay: the XML parser itself.

### Changes:
- **Switched to `lxml`**: I replaced the standard `xml.etree` with the `lxml` library. This library uses fast C-code to handle XML data much quicker.
- **Direct Access**: Instead of searching for tags by name (which is slow), I accessed the data by its position. This removed millions of unnecessary search operations.

### Metrics after Phase 2:
- **Runtime:** 22.5 Seconds
- **Function Calls:** 5.4 Million



## 4. Final Comparison

Using techniques common in high-performance environments, the system's speed improved significantly.

| Stage | Runtime | Function Calls | Efficiency Gain |
| :--- | :--- | :--- | :--- |
| **Baseline** | 49.7s | 84.5M | - |
| **Phase 1 (Slots)** | 44.7s | 72.9M | 11.6M calls saved |
| **Phase 2 (lxml)** | **22.5s** | **5.4M** | **79.1M calls saved** |



## 5. Concurrency Analysis (Threading & Multiprocessing)

I evaluated using multiple threads or processes but chose to remain single-threaded for the following reasons:

- **Multi-threading**: Because the task is CPU-bound, Python’s GIL would prevent true parallel execution, likely making the code slower due to lock contention.
- **Multi-processing**: I considered partitioning the N unique products and processing them in parallel using multiprocessing. However, I decided against it because the profiler showed that the bottleneck was the streaming XML parsing, not the netting logic. Since the settlement phase already runs in under 1 second, the overhead of managing multiple processes and merging the results would likely make the system slower and more complex without any real gain.



## 6. Moving to modern Python releases

Upgrading to Python 3.11 resulted in a ~25% performance boost. This improvement is primarily attributed to the Specializing Adaptive Interpreter (PEP 659), which introduces runtime optimizations similar to a JIT compiler to accelerate the execution of 'hot' code paths.



## Conclusion
The engine now runs with **linear complexity**, meaning it scales smoothly as data grows. The final version is 55% faster and uses 93% fewer function calls than the original code.