from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential


def retryable():
    return retry(
        retry=retry_if_exception_type((TimeoutError, ConnectionError, RuntimeError)),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        stop=stop_after_attempt(3),
        reraise=True,
    )
