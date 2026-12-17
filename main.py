
from lib import file_manager
from lib import mathC

import random
import math


def make_random_variables():

    # orginella variabler
    # använd seeds senare
    h = random.uniform(20, 200)
    r_b = random.uniform(1, 4)
    r_a = random.uniform(0.15, 0.6)

    friktionskoefficient = 0.0015

    m_b = random.uniform(2000, 20000)
    m_v = random.uniform(10000, 100000)
    mu = random.uniform(10000, 100000)

    theta = random.uniform(math.pi/6, 5*math.pi/6)

    # sparar dem

    original_variables = {
        "h": h,
        "r_b": r_b,
        "r_a": r_a,
        "friktionskoefficient": friktionskoefficient,
        "m_b": m_b,
        "m_v": m_v,
        "mu": mu,
        "theta": theta
    }

    return original_variables


def main():

    current_manager = file_manager.get_manager()

    original_variables = make_random_variables()

    # tillåtna gränser
    limits = {
        "h": (20, 200),
        "r_b": (1, 4),
        "r_a": (0.15, 0.6),
        "m_b": (2000, 20000),
        "m_v": (10000, 100000),
        "mu": (10000, 100000),
        "theta": (math.pi/6, 5*math.pi/6)
    }

    # optimering
    optimization = mathC.optimize_variables(
        original_variables,
        limits,
        iterations=20
    )

    if optimization is None:
        print("Test skipped: initial variables invalid.")
        return

    optimized_variables = optimization["optimized_variables"]

    # beräknar slutresultatet
    calculated_variables = mathC.calculate_all(
        optimized_variables["m_v"],
        optimized_variables["m_b"],
        optimized_variables["mu"],
        optimized_variables["friktionskoefficient"],
        optimized_variables["r_a"],
        optimized_variables["r_b"],
        optimized_variables["theta"],
        optimized_variables["h"]
    )

    if calculated_variables is None:
        print("Test skipped: no valid solution.")
        return

    # beräknar energi och verkningsgrad
    energy_variables = mathC.calculate_energy(
        optimized_variables["m_v"],
        optimized_variables["h"],
        calculated_variables["E_friction"]
    )

    calculated_variables.update(energy_variables)

    # sparar resultatet
    result = {
        "metadata": {
            "test_number": current_manager["test_count"] + 1,
            "date": str(file_manager.current_date),
            "status": "successful"
        },

        "original_variables": original_variables,

        "optimized_variables": optimized_variables,

        "calculated_variables": calculated_variables
    }

    print("\n--- resultat ---")
    print(result)

    print("\n--- VERKNINGSGRAD ---")
    print(f"Efficiency: {calculated_variables['efficiency']:.4f}%")

    # uppdaterar manager och sparar fil
    file_manager.update_manager(result)

    file_manager.save_file(result, "")

    updated_manager = file_manager.get_manager()

    print("\n--- updatera manager ---")
    print(updated_manager)


if __name__ == "__main__":
    main()
