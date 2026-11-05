# LoanCalculator

A calculator to get the monthly cost of a house.

Enter the house price, the down payment (the loan is what is left), the interest rate,
the amortization (0, 1 or 2 % of the loan per year), the monthly fee and "Other". The app
shows the monthly cost at the entered rate and at +1, +2 and +3 percentage points.

Monthly cost = loan × (rate + amortization) ÷ 12 + monthly fee + other.

The cost is also shown after the Swedish interest tax deduction: 30 % of the yearly
interest up to 200 000 SEK and 21 % of the interest above that.

## Saving and comparing houses

Give a house a name and press **Save**. Saved houses appear in the **Compare** table,
sorted by monthly cost after tax. Click ☆ to make a house the benchmark: it stays on top,
and every other house shows how much more or less it costs per month after tax. **Load** puts a house back
into the form, **Delete** removes it. Saving under an existing name replaces it.

Houses are stored in `data/houses.json` in this folder (mounted into the container at
`/data`), so they survive restarts and rebuilds. The folder is ignored by git.

## Run

```sh
make         # list all commands
make up      # build and start in the background
make stop    # stop it
```

Then open http://localhost:7070. Other targets: `make run` (foreground), `make restart`,
`make logs`, `make clean`. Use another port with `make up PORT=9000`, or another data
folder with `make up DATA=/path/to/folder`.

Without make:

```sh
docker build -t loancalculator .
docker run --rm -p 7070:8000 -v "$PWD/data:/data" loancalculator
```

Everything runs in a single container: a small Python server (standard library only,
`server.py`) serves the page in `app/` and a JSON API at `/api/houses`. The calculation
runs in the browser.
