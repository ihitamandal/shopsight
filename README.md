## Assignment Description
This assignment is a streamlit dashboard that highlights sales trends from a given product and generates insights from the given trends.

Given the time and financial constraints this dashboard provides the following:
1. Text box for user to provide the product they would like to search for
2. Utilize an LLM to gather the relevant data for that product
3. Generate line graph of historic sales over time
4. Provide the option for LLM-generated insights on the historical trends

The demo in shopsight_demo.mov provides a demonstration of the dashboard's functionality and how to navigate it. 

**Note**: The assignment uses the Qwen3-14B model for all LLM generation (product query and insights generation) due to financial constraints preventing me from using GPT or Sonnet models. As a result, because the model is hosted locally, the LLM-generated parts may take extra time to load.

## Prioritization
The main priority of this assignment was to get at least one end-to-end core user flow working. In this case, that flow is to allow the user to search for a product, and generate the historical sales over time visualization, as well as generate insights on past trends. The only mocked part in this assignment is mocking the modeling to predict the forecasts of the next month's sales trends.

## How to run locally
Install the requirements from requirements.txt:
```bash
pip install -r requirements.txt
```

Run the following command to download the data into a local DuckDB database:
```bash
python data/save_data.py
```

Run the following command from the main shopsight directory:

```bash
streamlit run app/streamlit_dashboard.py
```

## Current Gaps and Future Work
There are a few directions for improved functionality of this dashboard:
1. Improving the LLM prompting strategy to create the SQL query and insights summary. Currently the LLM does not have much good knowledge on the difference between some column names, such as prod_name and product_type_name, so giving it more context or examples and allowing it to try to run some queries to see what gives the best result would be more helpful. The insights summary can also be further refined to be more tailored to what the user wants to know (potentially allowing the user to ask what they would like insights on).
2. Improving the latency in the dashboard. Currently the LLM generation is quite slow, as the Qwen model is hosted locally and has to load the checkpoints every time it is called. This could be addressed by using other models, such as GPT or Sonnet.
3. Currently, the forecasts of the next month's trends are mocked. Future work would involve building and adding a model to predict such forecasts and provide suggestions.
