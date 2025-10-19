import duckdb
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
import os
import re

# Function to convert natural language to SQL using LLMs
def nl_to_sql_llama(user_query, columns, table_name="merged"):
    model_name = "Qwen/Qwen3-14B"

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        device_map="auto",
        dtype=torch.float16,
    )
    model = model.eval()

    llm = pipeline("text-generation", model=model, tokenizer=tokenizer, device_map="auto")


    prompt = f"""
GENERAL INFO
----
You are an assistant that converts a user's natural language query into a DuckDB SQL query. Please note we would like the query to return as many results as possible so the query should be as general as possible (e.g. use keywords such as LIKE or case-insensitive queries) There is a table {table_name} that contains the following columns: {columns}


USER QUERY
----
"{user_query}"


OUTPUT FORMAT
----
```sql
<YOUR CODE HERE>
```
"""

    # prepare the model input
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
    sql_query = tokenizer.decode(output_ids[index:], skip_special_tokens=True).strip("\n")

    # Remove ``` and any surrounding whitespace/newlines
    sql_query = re.sub(r"```", "", sql_query).strip()

    # Regex to capture SELECT ... (ends with optional semicolon)
    pattern = r"(SELECT\s.+?;?)$"
    matches = re.findall(pattern, sql_query, flags=re.IGNORECASE | re.DOTALL)

    if matches:
        sql_query = matches[0].strip()
        # Remove trailing semicolon for DuckDB
        if sql_query.endswith(";"):
            sql_query = sql_query[:-1]
        return sql_query
    else:
        # fallback: return the whole string stripped
        return sql_query.strip()

    return sql_query


def get_data(user_query):
    # user_input = "Give me all Ava blouse"
    con = duckdb.connect("data/processed/shopsight.duckdb")

    columns = con.execute("PRAGMA table_info(merged)").fetchall()

    sql_query = nl_to_sql_llama(user_query=user_query, columns=columns)

    # Run SQL on DuckDB
    try:
        df = con.execute(sql_query).fetchdf()
        return df
    except Exception as e:
        print("Error executing SQL:", e)
        return None
