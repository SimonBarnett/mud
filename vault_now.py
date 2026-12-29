"""Vault chores in the current vault. This ritual does not walk.

Reset walks from the Trainer to the vault and back.
"""
import reset
import ritual_stall

ritual_stall.begin("vault")
print("VAULT start")
reset.vault_gold(force=True, walk=False)
print("DONE vault")
ritual_stall.finish("DONE vault")
