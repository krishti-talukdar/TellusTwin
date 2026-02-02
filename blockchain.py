import hashlib
from datetime import datetime

class TellusChain:
    def __init__(self):
        self.chain = [{"timestamp": str(datetime.now()), "data": "Genesis: Monabari Init", "hash": "0000"}]

    def generate_block_hash(self, data, last_hash):
        block_content = f"{data}{last_hash}{datetime.now()}"
        return hashlib.sha256(block_content.encode()).hexdigest()

    def add_event(self, event_data):
        last_hash = self.chain[-1]['hash']
        new_hash = self.generate_block_hash(event_data, last_hash)
        self.chain.append({"timestamp": str(datetime.now()), "data": event_data, "hash": new_hash})

    def get_all_blocks(self):
        return self.chain