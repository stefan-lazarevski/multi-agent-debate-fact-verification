import time


class RateLimiter:
    """Remembers the requests (and their tokens) from the last 60 seconds for one model
    and waits if a new request would go over the free tier limits."""

    def __init__(self, requests_per_minute=None, tokens_per_minute=None):
        self.rpm = requests_per_minute
        self.tpm = tokens_per_minute
        self.history = []  # [time, tokens] for each request

    def wait(self, tokens=0):
        waited = 0
        while True:
            now = time.time()
            self.history = [h for h in self.history if now - h[0] < 60]
            used_tokens = sum(h[1] for h in self.history)

            too_many_requests = self.rpm and len(self.history) >= self.rpm
            too_many_tokens = self.tpm and self.history and used_tokens + tokens > self.tpm
            if not too_many_requests and not too_many_tokens:
                break
            time.sleep(1)
            waited += 1

        self.history.append([time.time(), tokens])
        return waited

    def set_last_tokens(self, tokens):
        # we only have an estimate before the request, the API tells us the real number after
        if self.history:
            self.history[-1][1] = tokens
