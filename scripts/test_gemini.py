from modules.gemini_client import generate_response

prompt = "What is a mineral assay certificate? Explain in two sentences."

response = generate_response(prompt)

print("\nGEMINI RESPONSE:")
print(response)