from __future__ import annotations
from abc import ABC, abstractmethod


class State(ABC):
    @abstractmethod
    def __init__(self) -> None:
        self.next_states: list[State] = []

    @abstractmethod
    def check_self(self, char: str) -> bool:
        """
        function checks whether occured character is handled by current ctate
        """
        pass

    def check_next(self, next_char: str) -> State | Exception:
        for state in self.next_states:
            if state.check_self(next_char):
                return state
        raise NotImplementedError("rejected string")


class StartState(State):
    def __init__(self):
        super().__init__()

    def check_self(self, char):
        return False


class TerminationState(State):
    def __init__(self) -> None:
        super().__init__()

    def check_self(self, char: str) -> bool:
        return False


class DotState(State):
    """
    state for . character (any character accepted)
    """

    def __init__(self):
        super().__init__()

    def check_self(self, char: str) -> bool:
        return isinstance(char, str) and len(char) == 1


class AsciiState(State):
    """
    state for alphabet letters or numbers
    """

    def __init__(self, symbol: str) -> None:
        super().__init__()
        self.curr_sym = symbol

    def check_self(self, curr_char: str) -> bool:
        return curr_char == self.curr_sym


class StarState(State):
    def __init__(self, checking_state: State):
        super().__init__()
        self.checking_state = checking_state

    def check_self(self, char):
        return False


class PlusState(State):
    def __init__(self, checking_state: State):
        super().__init__()
        self.checking_state = checking_state

    def check_self(self, char):
        return False


class RegexFSM:
    def __init__(self, regex_expr: str) -> None:
        self.regex_expr = regex_expr
        self.curr_state: State = StartState()

        prev_tail: State = self.curr_state
        last_atom: State | None = None
        owner_of_last_atom: State | None = None

        for char in regex_expr:
            if char in ("*", "+"):
                if last_atom is None or owner_of_last_atom is None:
                    raise AttributeError(f"Quantifier '{char}' has nothing to apply to")

                if char == "*":
                    quant_state: State = StarState(last_atom)
                else:
                    quant_state = PlusState(last_atom)

                if char == "*":
                    if last_atom in owner_of_last_atom.next_states:
                        owner_of_last_atom.next_states.remove(last_atom)
                    owner_of_last_atom.next_states.append(quant_state)
                    quant_state.next_states.append(last_atom)
                    last_atom.next_states.append(quant_state)
                    prev_tail = quant_state
                else:
                    last_atom.next_states.append(quant_state)
                    quant_state.next_states.append(last_atom)
                    prev_tail = quant_state

                last_atom = None
                owner_of_last_atom = None
                continue

            new_state = self.__init_next_state(char, prev_tail, last_atom)
            prev_tail.next_states.append(new_state)
            owner_of_last_atom = prev_tail
            last_atom = new_state
            prev_tail = new_state

        self.termination_state = TerminationState()
        prev_tail.next_states.append(self.termination_state)

    def __init_next_state(
        self, next_token: str, prev_state: State, tmp_next_state: State | None
    ) -> State:
        new_state: State

        match next_token:
            case next_token if next_token == ".":
                new_state = DotState()
            case next_token if next_token == "*":
                if tmp_next_state is None:
                    raise AttributeError("'*' has nothing to apply to")
                new_state = StarState(tmp_next_state)
                # here you have to think, how to do it.
            case next_token if next_token == "+":
                if tmp_next_state is None:
                    raise AttributeError("'+' has nothing to apply to")
                new_state = PlusState(tmp_next_state)
            case next_token if next_token.isascii() and (
                next_token.isalpha() or next_token.isdigit()
            ):
                new_state = AsciiState(next_token)
            case _:
                raise AttributeError("Character is not supported")

        return new_state

    def check_string(self, text: str) -> bool:
        return self._match(self.curr_state, text, 0, set())

    def _match(self, state: State, text: str, i: int, visited: set) -> bool:
        key = (id(state), i)
        if key in visited:
            return False
        visited = visited | {key}

        if isinstance(state, TerminationState):
            return i == len(text)

        if isinstance(state, StartState):
            for nxt in state.next_states:
                if self._match(nxt, text, i, visited):
                    return True
            return False

        if isinstance(state, StarState):
            for nxt in state.next_states:
                if self._match(nxt, text, i, visited):
                    return True
            return False

        if isinstance(state, PlusState):
            for nxt in state.next_states:
                if self._match(nxt, text, i, visited):
                    return True
            return False

        if i < len(text) and state.check_self(text[i]):
            for nxt in state.next_states:
                if self._match(nxt, text, i + 1, set()):
                    return True
        return False


if __name__ == "__main__":
    regex_pattern = "a*4.+hi"
    regex_compiled = RegexFSM(regex_pattern)
    print(regex_compiled.check_string("aaaaaa4uhi"))  # True
    print(regex_compiled.check_string("4uhi"))  # True
    print(regex_compiled.check_string("meow"))  # False
