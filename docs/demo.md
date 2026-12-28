# Running the project without my data

My original records contain personal health information, so I did not publish the raw CSV files. I included a small demo to show how the code can be run.

From the repository directory:

```bash
pip install -r requirements.txt
python scripts/run_demo.py
```

The script creates 84 completely fictional indoor rides, a fictional calendar dated in 2000, and paired Huawei and power-source records. It also creates fictional Zwift activity entries to exercise the date-matching rules. The numbers come from simple formulas and a fixed random seed, not my records or fitted parameters. No calendar-group effect is deliberately added.

The demo runs data preparation, EDA, hypothesis testing, both regressions and the summary plot. All inputs and generated outputs are written under `outputs/demo/` by default. The folder is marked as fictional and ignored by Git. It does not read or overwrite the personal data or the published project figures.

The example is only a code demonstration. Its results are not evidence about my cycling performance or the menstrual cycle.
