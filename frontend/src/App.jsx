import { useEffect, useState } from "react";
import axios from "axios";

function App() {
  const [title, setTitle] = useState("");
  const [amount, setAmount] = useState("");
  const [expenses, setExpenses] = useState([]);

  const fetchExpenses = async () => {
    const res = await axios.get("http://127.0.0.1:5000/expenses");
    setExpenses(res.data);
  };

  useEffect(() => {
    fetchExpenses();
  }, []);

  const addExpense = async () => {
    if (!title || !amount) return;

    await axios.post("http://127.0.0.1:5000/expenses", {
      title,
      amount: Number(amount), // USD
    });

    setTitle("");
    setAmount("");
    fetchExpenses();
  };

  const total = expenses.reduce((sum, e) => sum + e.amount, 0);

  return (
    <div style={{ padding: 20 }}>
      <h2>Expense Tracker (USD → INR)</h2>

      <input
        placeholder="Expense Title"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
      />
      <br /><br />

      <input
        placeholder="Amount in USD"
        type="number"
        value={amount}
        onChange={(e) => setAmount(e.target.value)}
      />
      <br /><br />

      <button onClick={addExpense}>Add Expense</button>

      <h3>Total (INR): ₹{total.toFixed(2)}</h3>

      <ul>
        {expenses.map((e, i) => (
          <li key={i}>
            {e.title} – ₹{e.amount.toFixed(2)}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default App;
