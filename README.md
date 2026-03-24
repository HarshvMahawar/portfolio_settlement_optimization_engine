# Bank Settlement Optimization

## Overview

This project implements a production-grade solution for optimizing internal financial transfers. It converts a large volume of portfolio-to-portfolio transactions into a minimal set of account-to-account settlements, while ensuring that the final state of all bank accounts remains correct.

Each bank transfer has a cost, so the primary goal is to **reduce the number of account transfers** without changing the resulting account balances.


## Problem Understanding

Portfolio transfers are tracked internally, but settlement happens at the **bank account level**. 

Because multiple portfolios may map to the same bank account and transfers can "cancel out" across portfolios, many internal movements do not need to be settled externally. These can be **netted** before sending instructions to the bank.

The challenge is to perform this netting efficiently and safely on large-scale input data.


## Approach

The solution avoids modeling portfolio transfers as a complex graph (as per product portfolio transfers can be structured as a graph) and instead works from a bottom-up perspective at the account level.

### 1. Streaming Aggregation
- The XML input is streamed using iterative parsing. This ensures the file is never loaded entirely into memory, keeping the memory profile low.
- Each portfolio transfer is mapped to its corresponding bank account using the provided JSON mapping.
- The net position is calculated for every unique combination of `(product, account)`.

### 2. Net Position Reduction
- Accounts with a net position of zero (where total buys equal total sells) are ignored entirely.
- Remaining accounts are categorized into:
  - **Creditors**: Accounts with a positive net balance.
  - **Debtors**: Accounts with a negative net balance.

### 3. Settlement Logic (Main)
- **Exact Matching**: Exact quantity matches between a debtor and a creditor are settled first to reduce the transfer count quickly as a single transfer can fulfill both.
- **Greedy Matching**: Remaining balances are settled by pairing debtors and creditors until all balances are zero given that with each transfer exactly 1 of both will be fulfilled.
- This produces the mathematical minimum number of transfers needed to reach the target state.


## Correctness Strategy (During runtime)

Since the expected final account balances are not provided in the input, the system uses a **Runtime Validation** strategy:

1. The expected balances are computed from the original raw portfolio transfers.
2. The balances implied by the newly generated account transfers are computed separately.
3. The output is accepted and written only if both states are exactly identical.


## Performance Characteristics (with given input)

- **Input Scale**: Processes around 2.3 million portfolio transfers.
- **Optimization Results**: Consolidates 2.3M records into exactly 5702 account transfers.
- **Efficiency**: XML parsing is streamed to prevent memory pressure.
- **Complexity**: Aggregation and settlement logic are linear relative to the number of records.


## Technical Decisions

- **Decimal**: Used instead of standard floats to avoid the precision and rounding issues common in financial data.
- **Standard Library Focus**: Used built-in Python libraries to ensure it is lightweight while providing performance through efficient logic.
- **Modularity**: Logic is split into small, focused modules (IO, Models, Logic, Validation) to ensure the code is extensible and easy to test.


## Project Structure

```text
src/
- bank_settlement/
    - io/               # XML / JSON readers & writers
    - models/           # Models and data classes
    - settlement_logic/ # Aggregation and netting logic
    - validation/       # Runtime balance checks
    - main.py           # CLI entry point

tests/
- fixtures/             # Sample XML and account mappings for testing
- test_end_to_end.py
- test_portfolio_aggregation.py
- test_product_settlement.py
```


## Running the Project

The solution is containerized using Docker to ensure a consistent environment. To run the project as specified, follow these steps:

### 1. Build the Image
From the root directory of the project, run the following command to build the Docker image:

```bash
docker build -t assignment .
```

### 2. Run the Settlement
Use the following command to execute the settlement process:

```bash
docker run --rm \
  -v ~/Documents/input:/input \
  -v ~/Documents/output:/output \
  assignment \
  /input/accounts.json /input/trsfs.xml /output/output_harsh.xml
```

### 3. Expected output

```bash
1. Starting Bank Settlement Process
2. Loading account mappings from: /input/accounts.json
3. Processing and aggregating portfolio transfers from: /input/trsfs.xml
   ... 500000 transfers processed
   ... 1000000 transfers processed
   ... 1500000 transfers processed
   ... 2000000 transfers processed
   ... 2325046 transfers processed
4. Aggregation complete - Found 5206 products
5. Optimal transfers are generated - Validating:
6. Runtime Validation PASSED: Account transfers will generate expected account states
7. Total account transfers generated: 5702 and written to /output/output_harsh.xml
```


## Testing using tox (Tests: Pytest, Formatting + Linting + Static: Black & Ruff)

Extensive testing is included to ensure the system handles edge cases correctly and maintains financial integrity with well-formatted code:

* **Unit Tests**: Focus on specific aggregation and netting logic within individual modules.
* **End-to-End Tests**: Validate the entire pipeline to ensure that the final account balances match the source data perfectly.
* **Execution**: To run tests and linting + formatting + static checks run below code (overrides CLI entrypoint).

```bash
docker run --rm --entrypoint tox assignment
```

### Expected output

```bash
py39: commands[0]> pytest
============================= test session starts ==============================
platform linux -- Python 3.9.25, pytest-8.4.2, pluggy-1.6.0
cachedir: .tox/py39/.pytest_cache
rootdir: /app
configfile: pyproject.toml
collected 10 items

tests/test_end_to_end.py .                                               [ 10%]
tests/test_portfolio_aggregation.py ..                                   [ 30%]
tests/test_product_settlement.py .......                                 [100%]

============================== 10 passed in 0.10s ==============================
py39: OK ✔ in 11.07 seconds
lint: install_deps> python -I -m pip install black ruff
lint: install_package> python -I -m pip install --force-reinstall --no-deps /app/.tox/.tmp/package/2/bank_settlement-0.1.0.tar.gz
lint: commands[0]> black --check src tests
All done! ✨ 🍰 ✨
22 files would be left unchanged.
lint: commands[1]> ruff check src tests
All checks passed!
  py39: OK (11.07=setup[10.74]+cmd[0.33] seconds)
  lint: OK (23.02=setup[22.53]+cmd[0.46,0.02] seconds)
  congratulations :) (34.12 seconds)
```


## Summary

This solution focuses on **correctness, performance, and clarity**. By utilizing iterative parsing and a bottom-up netting approach, it successfully reduces millions of internal portfolio transfers into a minimal set of bank instructions while preserving the exact final account state.


## LLM Usage

I limited my LLM usage to exploring libraries that assist with XML data, as I had not worked with that format before, and for rephrasing this README to properly convey my intent. Since this project highlights a key problem in the HFT and financial industry, I wanted to implement the solution myself, leveraging my past experience in Python development and my recent learnings.