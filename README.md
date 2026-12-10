# *MyRasa SmartMart: Measuring Smart Retail Success*

**[▶ Open the live dashboard](https://dewpoint-analytics.github.io/myrasa-kpi-dashboard/)**

*How will management know whether a smart retail strategy is actually working? This case file builds a KPI framework for a Malaysian grocer's smart-store pilot and shows, through an interactive dashboard, how the scale-up decision would be made.*

## *The business question*

*MyRasa SmartMart, a neighbourhood grocer with 21 outlets, has piloted smart retailing in five stores: self-checkout kiosks, a shopping app, click-and-collect, trained SmartStore Hosts and opt-in personalisation. Adoption is uneven, customers worry about privacy, and the investment has to pay. At the month-9 review, management must decide whether to scale, keep testing or pause, and needs evidence rather than impressions to do it.*

## *My approach*

- *Turned each pilot problem in the case into one measurable objective.*
- *Built a framework of six KPIs (four leading, two lagging) and four guardrails, mapped across the customer journey using the TOE framework.*
- *Used difference-in-differences against matched comparison outlets, so promotions and festive seasons are not credited to the strategy.*
- *Set green / amber / red decision rules in advance, with owners and a daily, weekly and monthly review cycle.*

## *What the work shows*

- *Success is not adoption or sales. It is customers shopping more easily, coming back, and the stores earning more after the extra costs.*
- *Trust is an operating rule, not a slogan: a breached guardrail (privacy, price accuracy, system availability or access to a person) blocks expansion, however good sales look.*
- *In the demo scenario the month-9 gate is **Green**: 5 of 6 KPIs meet target and contribution is +RM 1.9k per outlet per month above comparison stores. Customer effort misses its target, showing that the rules allow one miss but still flag what to fix.*
- *Early losses are expected: contribution dips in months 1–2 before overtaking comparison stores, which is why the decision waits until month 9.*

## *The dashboard*

*A single self-contained HTML page built with D3.js. It contains the decision gate, six KPI cards, pilot vs comparison trend charts with the baseline shaded, and a guardrail table. Hover over any chart to see its values.*

*A live explorer runs on 1,000 hypothetical shopper visits (`data/visits.csv`) across the five pilot outlets, their matched comparison outlets, six STP segments and four checkout channels. Filter by outlet, segment, channel or journey stage and every KPI, TOE rating, chart and the gate recalculates with the same rules. A customer-journey panel (pre-purchase, in-store, post-purchase) and a "who is left behind?" segment view come from the same visits, and the selection can be downloaded as CSV.*

*The Databricks notebook (Part 2) loads the same `data/` files and reproduces the dashboard's KPIs, TOE ratings and gate for any month and filter.*

*A TOE panel groups the KPIs and guardrails into Technology, Organisation and Environment contexts, rates each context as Ready, Needs work or At risk, and says what it means for management.*

*A scenario lab at the top makes the data playable. Pick a month to load a hypothetical seasonal scenario (festive peaks tend to come out Green, school holidays Red and then Amber while guardrails recover), or drag four levers (shopper demand, kiosk reliability, Host staffing and customer trust) and watch the decision, KPIs, charts and guardrails update. The decision rules never change. "Original case data" restores the scenario described above. View it at the link above, or download `index.html` and open it in any browser. It works offline.*

> ⚠️ *All dashboard figures are hypothetical. They were invented to show how management would use the framework. They are not case findings or forecasts.*

## *A note on sources*

*"Transforming the Malaysian Retail Experience through Smart Retailing: A Strategic Marketing Challenge for MyRasa SmartMart". The original case materials are not included. Only my own analysis is shared here.*

*Prepared by Shabnam Mohammed Sameer.*
