import re
import pandas as pd
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from product_query import get_data
import duckdb

# Function to summarize insights in the given data using LLMs
def summarize_insights(sales_df):
    model_name = "Qwen/Qwen3-14B"

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        device_map="auto",
        dtype=torch.float16,
    )
    model = model.eval()

    llm = pipeline("text-generation", model=model, tokenizer=tokenizer, device_map="auto")

    product_name = sales_df.iloc[0]['prod_name']

    # Convert DataFrame to simple text table (or stats)
    sales_df = sales_df.groupby('t_dat').agg(total_sales=('price', 'sum')).reset_index()
    sales_df_sorted = sales_df.sort_values('t_dat')
    total_sales = sales_df_sorted['total_sales'].sum()
    avg_sales = sales_df_sorted['total_sales'].mean()
    max_sales = sales_df_sorted['total_sales'].max()
    max_date = sales_df_sorted.loc[sales_df_sorted['total_sales'].idxmax(), 't_dat'].strftime("%Y-%m-%d")
    min_sales = sales_df_sorted['total_sales'].min()
    min_date = sales_df_sorted.loc[sales_df_sorted['total_sales'].idxmin(), 't_dat'].strftime("%Y-%m-%d")
    
    prompt = f"""
You are an expert e-commerce analyst. Provide a concise, clear, and human-readable summary of sales insights.

Product: {product_name}
Total Sales: {total_sales:.2f}
Average Daily Sales: {avg_sales:.2f}
Highest Sales: {max_sales:.2f} on {max_date}
Lowest Sales: {min_sales:.2f} on {min_date}
Product Name: {product_name}

Please summarize any trends, spikes, or patterns in a few sentences.
"""

    messages = [
        {"role": "user", "content": prompt}
    ]
    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False # Switches between thinking and non-thinking modes. Default is True.
    )
    model_inputs = tokenizer([text], return_tensors="pt").to(model.device)

    # conduct text completion
    generated_ids = model.generate(
        **model_inputs,
        max_new_tokens=32768
    )
    output_ids = generated_ids[0][len(model_inputs.input_ids[0]):].tolist()
    # parsing thinking content
    try:
        # rindex finding 151668 (</think>)
        index = len(output_ids) - output_ids[::-1].index(151668)
    except ValueError:
        index = 0

    thinking_content = tokenizer.decode(output_ids[:index], skip_special_tokens=True).strip("\n")
    llm_output = tokenizer.decode(output_ids[index:], skip_special_tokens=True).strip("\n")

    return llm_output
