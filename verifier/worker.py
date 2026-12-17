"""Bound SymPy work at external boundaries. Reuse a process across items."""
import atexit
from multiprocessing import get_context
from threading import Lock

from schemas.assessment import ItemSpec, VerificationProof
from schemas.evidence import VerificationGateStatus as Status
from verifier.answer_checks import grade_response, verify_stem_item


def _serve(channel):
    while True:
        try:
            item, response = channel.recv()
        except EOFError:
            return
        try:
            result = verify_stem_item(item) if response is None else grade_response(item, response)
        except Exception:
            result = None
        channel.send(result)


class SolverWorker:
    def __init__(self, timeout=8.0):
        self.timeout = timeout
        self.lock = Lock()
        self.process = None
        self.channel = None

    def close(self):
        if self.channel is not None:
            self.channel.close()
            self.channel = None
        if self.process is not None:
            if self.process.is_alive():
                self.process.terminate()
            self.process.join(timeout=2)
            self.process = None

    def run(self, item: ItemSpec, response: str | None = None):
        with self.lock:
            try:
                if self.process is None or not self.process.is_alive():
                    self.close()
                    ctx = get_context("spawn")
                    self.channel, child = ctx.Pipe()
                    self.process = ctx.Process(target=_serve, args=(child,), daemon=True)
                    self.process.start()
                    child.close()
                self.channel.send((item, response))
                if self.channel.poll(self.timeout):
                    result = self.channel.recv()
                    if result is not None:
                        return result
            except (OSError, EOFError):
                pass
            self.close()
        reason = "Solver timed out or unavailable. Review required."
        if response is not None:
            return {"item_id": item.item_id, "graded": False, "is_correct": None,
                    "status": Status.REVIEW_REQUIRED.value, "feedback": reason}
        return VerificationProof(status=Status.REVIEW_REQUIRED, dsl_type=item.item_type,
                                 failure_reasons=[reason])


solver = SolverWorker()
atexit.register(solver.close)
