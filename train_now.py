"""Ask the agent to research and purchase the best skills.

The Train button starts this ritual. It starts the stall monitor and wakes
the agent. It sends no Discworld commands.
"""
import reset_routes
import ritual_stall

ritual_stall.begin("train")
trainer = reset_routes.trainer_routes()
label = trainer.get("label") or trainer.get("id") or "the selected trainer"
reason = "research and purchase the best skills at " + str(label)
print("TRAIN request", reason)
ritual_stall.note("TRAIN " + reason)
ritual_stall.wake("train", reason)
print("DONE train requested")
ritual_stall.finish("DONE train requested")
