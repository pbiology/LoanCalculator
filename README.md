# LoanCalculator

A calculator to get the monthly cost of a house.

Enter the house price, the down payment (the loan is what is left), the interest rate,
the amortization (0, 1 or 2 % of the loan per year), the monthly fee and "Other". The app shows the monthly cost at the entered rate and at
+1, +2 and +3 percentage points.

Monthly cost = loan × (rate + amortization) ÷ 12 + monthly fee + other.

The cost is also shown after the Swedish interest tax deduction: 30 % of the yearly
interest up to 200,000 SEK and 21 % of the interest above that.

## Run

```sh
make up      # build and start in the background
make stop    # stop it
```

Then open http://localhost:7070. Other targets: `make run` (foreground), `make restart`,
`make logs`, `make clean`. Use another port with `make up PORT=9000`.

Without make:

```sh
docker build -t loancalculator .
docker run --rm -p 7070:80 loancalculator
```

Everything is in a single container (nginx serving one static page); the calculation runs in the browser.
