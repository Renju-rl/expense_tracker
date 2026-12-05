import json
from flask import Flask, request, redirect, render_template
from datetime import date
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

load_dotenv()

app = Flask(__name__)

llm = ChatGoogleGenerativeAI(
    model='gemini-3.5-flash-lite',
    temperature= 0
)

prompt = PromptTemplate(
    input_variables=['details'],
    template="""
    Your are expense management assistant.
    Analyze the following details.
    {details}
    
    Identify the correct category from:
    Food, Transport / Fuel, Shopping, Bills,
    Entertainment, Health, Education, Travel, Other.

    Return only valid JSON in this formate:

    {{
        "title": "Petrol",
        "amount": 130,
        "category": "Transport / Fuel",
        "date": "2026-12-02",
        "description": "Petrol for bike"
    }}

    Do not include markdown or additional text.
    """            
)
chain = prompt | llm

def load_expenses():
    try:
        with open('expenses.json','r') as file:
            return json.load(file)
    except FileNotFoundError:
        return []

@app.route('/')
def home():
    expenses = load_expenses()
    return render_template(
        "index.html",
        expenses=expenses,
        today = date.today().isoformat()
    )

@app.route('/add_expense',methods=['POST'])
def add_expense():
    title = request.form['title']
    amount = request.form['amount']
    expense_date = request.form['date']
    description = request.form['description']

    details = f"""
    Titel : {title}
    Amount : {amount}
    Date: {expense_date}
    Description: {description}
    """
    try:
        response = chain.invoke({'details':details})
        ai_result = response.content[0]['text']
        expense = json.loads(ai_result)
        expenses = load_expenses()
        expenses.append(expense)

        with open('expenses.json','w') as file:
            json.dump(expenses,file,indent=4)

            return redirect('/')
    except Exception as e:
        print("Error:", e)
        return "Unable to process expense. Please try again.", 500
@app.route('/delete_expense/<int:index>')
def delete_expense(index):
    expenses = load_expenses()
    if 0<= index <len(expenses):
        expenses.pop(index)
    with open('expenses.json','w') as file:
        json.dump(expenses,file,indent=4)
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)