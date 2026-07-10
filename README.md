# Salary Insights Agent

## Why This Exists

Searching for salary info is painful. You Google a skill, open 10 tabs, scroll through Glassdoor, AmbitionBox, and PayScale — and still end up confused.

This agent does all of that **for you in seconds**. You type a skill, and it gives you a clean salary report.

## What It Does

You type: **"React developer"**

The agent will:
1. Search the web for salary pages about React developers
2. Pick the best results from Glassdoor, AmbitionBox, etc.
3. Scrape those pages to extract the actual salary numbers
4. Give you a clean report — salary by experience, by city, top-paying companies, and bonus info

You type: **"Data Scientist"** → same thing, but for Data Science salaries.

## How It Works

There are 3 main pieces:

**1. The Brain** — NVIDIA Nemotron LLM. It reads your question, decides what to do, and writes the final report.

**2. The Tools** — Firecrawl (searches & scrapes websites), Serpapi (Google search), Exa, Gmail. These are the tools that actually go out and fetch data from the internet.

**3. The Bridge (MCP)** — Model Context Protocol. This is what connects the Brain to the Tools. Without MCP, the LLM is smart but can't do anything. MCP gives it the ability to call tools, get results back, and use that data.

```
You → Gradio UI → LLM (thinks) → MCP → Tools (search & scrape) → LLM (formats) → You
```

## What is MCP?

MCP stands for **Model Context Protocol**. Think of it like a **universal remote** — instead of writing separate code for every tool (Firecrawl, Gmail, Serpapi...), MCP lets the LLM talk to ALL of them through one standard connection.

In this project, **Composio** hosts the MCP server. It holds all the tools and handles authentication. The LLM just says *"search for React salaries"* and MCP takes care of the rest.

## Tech Stack

| What | Why |
|------|-----|
| NVIDIA Nemotron | AI brain that thinks and writes |
| MCP + Composio | Connects the brain to tools |
| Firecrawl | Searches & scrapes salary websites |
| LangChain | Framework that wires everything together |
| Gradio | Simple web UI |

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file:
```
NVIDIA_API_KEY=your_key
COMPOSIO_API_KEY=your_key
```

Run:
```bash
python app.py
```

Open `http://localhost:7860` in your browser.

## Files

```
├── app.py              ← The entire agent + UI
├── requirements.txt    ← Python packages needed
├── .env                ← Your API keys
└── README.md           ← This file
```
