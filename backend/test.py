from app.core.llm import llm

response = llm.invoke(
    "Explain what a resume analysis agent does in two sentences."
)

print(response.content)