"""Primal-dual simplex with the Java program's seeded perturbation and ratio tests."""

from math import sqrt

from web.truss import (
    JavaRandom,
    SimplexProblem,
    Structure,
    move,
    parse_seed,
    parse_structure,
    product,
    ratio_test,
)

PERTURBATION_TOLERANCE = 1e-12
OPTIMAL_MU = 1e-10


class Simulation(SimplexProblem):
    def __init__(self, structure: Structure, seed: int) -> None:
        super().__init__(structure)
        rng = JavaRandom(seed)
        self.phase = "Perturbation"
        row_scale = [0.0] * self.rows
        self.dual_shift: list[float] = []
        for index, column in enumerate(self.columns):
            size, penalty = 0.0, 0.0
            for row, coefficient in column:
                squared = coefficient * coefficient
                size += squared
                row_scale[row] += squared
                penalty += self.objective[self.count + row] * coefficient
            self.dual.append(penalty - self.objective[index])
            self.dual_shift.append(rng.random() + sqrt(size))
        self.primal_shift = [rng.random() + sqrt(size) for size in row_scale]

    def pivot(self) -> None:
        mu, enter, leave = -1e300, -1, -1
        for index, (value, shift) in enumerate(
            zip(self.dual, self.dual_shift, strict=True)
        ):
            if shift > PERTURBATION_TOLERANCE and mu < -value / shift:
                mu, enter = -value / shift, index
        for index, (value, shift) in enumerate(
            zip(self.primal, self.primal_shift, strict=True)
        ):
            if shift > PERTURBATION_TOLERANCE and mu < -value / shift:
                mu, leave, enter = -value / shift, index, -1
        self.metric = mu
        if mu <= OPTIMAL_MU:
            self.terminate("Optimal")
            return
        if leave >= 0:
            dy = self.dual_direction(leave)
            enter = ratio_test(dy, self.dual, [mu * value for value in self.dual_shift])
            if enter == -1:
                self.terminate("Infeasible")
                return
            dx = self.primal_direction(enter)
        else:
            dx = self.primal_direction(enter)
            leave = ratio_test(
                dx, self.primal, [mu * value for value in self.primal_shift]
            )
            if leave == -1:
                self.terminate("Unbounded")
                return
            dy = self.dual_direction(leave)

        move(self.dual_shift, dy, enter)
        move(self.primal_shift, dx, leave)
        self.exchange(enter, leave, dx, dy)
        # The desktop adds the perturbation only while painting the frame.
        for variable, shift in zip(self.basic, self.primal_shift, strict=True):
            if variable < self.count:
                offset = mu * shift
                self.display[variable] += offset
                self.weights[variable] = self.display[variable] - offset

    def terminate(self, outcome: str) -> None:
        super().terminate(outcome)
        self.weight = product(self.costs, self.weights)


def create(parameters: str, data: str) -> Simulation:
    return Simulation(parse_structure(data), parse_seed(parameters))
