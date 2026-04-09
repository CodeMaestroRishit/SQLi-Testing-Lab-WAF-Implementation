# SQLi Testing Lab & WAF Implementation Walkthrough 🛡️

A comprehensive Ethical Hacking laboratory built with Python and Flask. This project is designed to demonstrate the mechanics of SQL Injection (SQLi), the severe impact of data breaches, and how to defend against them using both **Code-Level Mitigations** and **Infrastructure-Level Web Application Firewalls (WAFs)**.

## 🎯 Project Overview

This laboratory features an in-memory SQLite database that resets on every request (making it stateless and serverless-friendly). It provides two distinct attack scenarios to help students and security professionals understand real-world exploits:

1. **Phase 1: Authentication Bypass (Tautology)**
   - Simulates a vulnerable Admin Portal login.
   - Attackers use logic flaws (`admin' OR 1=1 --`) to completely bypass authentication systems.
2. **Phase 2: Data Exfiltration (The TalkTalk Scenario)**
   - Simulates a historical UNION-based SQL injection attack, specifically modeling the 2015 TalkTalk telecom breach.
   - Attackers abuse an unprotected E-commerce search bar to append queries (`' UNION SELECT customer_name, ssn FROM sensitive_data --`) and dump highly sensitive Social Security Numbers directly onto the HTML page.

---

## 🛠️ Mitigations Demonstrated

This lab advocates for a **Defense-in-Depth** approach to security.

* **Code-Level Protection (Prepared Statements):** Every vulnerable endpoint has a corresponding "Protected" endpoint. The protected endpoints utilize Parameterized Queries, proving how strict data typing neutralizes malicious SQL input.
* **Infrastructure-Level Protection (WAF):** This repository includes a guide to deploying the **Chaitin SafeLine WAF** to act as a reverse proxy shield in front of the application. 

---

## 🚀 Quick Start (Local Development)

### Prerequisites
* Python 3.x
* macOS / Linux / Windows

### Setup
1. Clone the repository and navigate into the directory:
   ```bash
   cd Ethical_Hacking
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the Flask application:
   ```bash
   python app.py
   ```
5. Navigate to `http://127.0.0.1:5050` in your web browser.

---

## 🌐 Deploy to Vercel (Free Hosting)

Because this application utilizes a stateless, in-memory SQLite implementation, it is 100% compatible with Vercel's Serverless Python runtimes!

You can deploy it instantly:
1. Ensure the `vercel.json` file is present in the repository root.
2. Use the Vercel CLI from your terminal:
   ```bash
   npx vercel
   ```
3. When prompted, select your directory (`./`), and ensure your **Project Name is all lowercase with no spaces** (e.g., `sqli-testing-lab`). 

---

## 🛡️ SafeLine WAF Deployment (Defense-in-Depth)

Want to prove that you can stop zero-day SQLi attacks before they even reach the Flask application? 

Check out the included [**SAFELINE_GUIDE.md**](./SAFELINE_GUIDE.md) document! It provides a step-by-step walkthrough on how to spin up a Dockerized Web Application Firewall on your machine, configure a reverse proxy, and capture attack traffic logic in a SIEM dashboard.

---

## ⚠️ Disclaimer
**For Educational Purposes Only.** 
This application is intentionally vulnerable. Do not deploy this application on a public-facing server without explicitly understanding the risks, or without deploying it behind rigid WAF policies and network restrictions.
