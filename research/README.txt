Research tool for the Discworld agent.

disc.exe must be running. The agent asks a question, and may include current game state such as skills.

  C:\Python\Python312\python.exe C:\mud\research_ask.py "Which fighting skills should I train next?" --context-file C:\mud\skills.txt

The host runs the lookup in the Research tab, saves the result to C:\mud\research\latest.txt, and also writes a timestamped copy in C:\mud\research\.

When spending XP, pass the current skills output as context before choosing what to train.
