
import math

# const ---
g = 9.81
# ----------


# simpla calculationer
def friction_force(mu, N, r_a):
    return mu * N * r_a

def friction_energy(F_f, h, r_b):
    return F_f * h / r_b

def calculate_k(mu, r_a, r_b):
    return (mu * r_a) / r_b


# spänning
def tension_1(m_v):
    return m_v * g

def tension_2(m_u, F_f, r_b):
    return m_u * g + F_f / r_b

def tension_2_from_k(m_u, k, N):
    return m_u * g + k * N


# normal krafter
def normal_force_from_mass(m_v, m_b):
    P = (m_v + m_b) * g
    return P

def normal_force(P, T2, theta):
    return math.sqrt(
        (P - T2 * math.cos(theta))**2 +
        (T2 * math.sin(theta))**2
    )


# räkan ut allt 😭💀

def calculate_all(m_v, m_b, m_u, mu, r_a, r_b, theta, h):

    P = normal_force_from_mass(m_v, m_b)
    k = calculate_k(mu, r_a, r_b)

    # T2 = m_u*g + k*N
    # N = sqrt((P - T2*cos(theta))² + (T2*sin(theta))²)

    # substituering av T2 intill normal kraft ekvationen

    a = k**2 - 1
    b = 2 * k * (m_u * g - P * math.cos(theta))
    c = P**2 - 2 * P * m_u * g * math.cos(theta) + (m_u * g)**2

    discriminant = b**2 - 4 * a * c

    # debugging
    print("\n--- DEBUGGING ---")
    print("P:", P)
    print("k:", k)
    print("a:", a)
    print("b:", b)
    print("c:", c)
    print("Discriminant:", discriminant)

    # hitta N
    if abs(a) < 1e-15:
        if abs(b) < 1e-15:
            raise ValueError("Kan inte beräkna normalkraften")
        N = -c / b

    else:
        if discriminant < 0:
            print("Ingen reell lösning för normalkraften.")
            return None

        N1 = (-b + math.sqrt(discriminant)) / (2 * a)
        N2 = (-b - math.sqrt(discriminant)) / (2 * a)

        # välj valiva positiva tal
        valid_solutions = [n for n in (N1, N2) if n >= 0]

        if not valid_solutions:
            print("Ingen positiv normalkraft lösning.")
            return None

        N = max(valid_solutions)

    # kvarstående kalylationer
    T1 = tension_1(m_v)
    T2 = tension_2_from_k(m_u, k, N)

    F_f = friction_force(mu, N, r_a)
    E_friction = friction_energy(F_f, h, r_b)

    return {
        "P": P,
        "k": k,
        "N": N,
        "T1": T1,
        "T2": T2,
        "F_f": F_f,
        "E_friction": E_friction
    }




# enerig of effektivitet
# behövs fixas, super super viktigt

def calculate_efficiency(E_in, E_out):
    if E_in <= 0:
        raise ValueError("Input energy must be positive")
    return (E_out / E_in) * 100


def calculate_energy(m_v, h, E_friction):
    E_out = m_v * g * h
    E_in = E_out + E_friction
    efficiency = calculate_efficiency(E_in, E_out)
    return {
        "E_in": E_in,
        "E_out": E_out,
        "efficiency": efficiency
    }


#numerisk optimization

def calculate_efficiency_from_variables(variables):
    calculated = calculate_all(
        variables["m_v"],
        variables["m_b"],
        variables["mu"],
        variables["friktionskoefficient"],
        variables["r_a"],
        variables["r_b"],
        variables["theta"],
        variables["h"]
    )

    if calculated is None:
        return None

    energy = calculate_energy(
        variables["m_v"],
        variables["h"],
        calculated["E_friction"]
    )

    return energy["efficiency"]


#detivera
def calculate_derivative(variables, variable, step, limits):

    plus_variables = variables.copy()
    minus_variables = variables.copy()

    lower, upper = limits[variable]

    plus_variables[variable] = min(
        variables[variable] + step, upper
    )
    minus_variables[variable] = max(
        variables[variable] - step, lower
    )

    eta_plus = calculate_efficiency_from_variables(plus_variables)
    eta_minus = calculate_efficiency_from_variables(minus_variables)

    if eta_plus is None or eta_minus is None:
        return None

    actual_step = (
        plus_variables[variable] - minus_variables[variable]
    )

    if actual_step == 0:
        return 0

    derivative = (eta_plus - eta_minus) / actual_step

    return derivative


# stegiv optimization

def optimize_variables(original_variables, limits, iterations=20):

    variables = original_variables.copy()
    best_efficiency = calculate_efficiency_from_variables(variables)

    if best_efficiency is None:
        print("Initial variables have no valid solution.")
        return None

    # första set som 5% av längden
    steps = {
        name: (upper - lower) * 0.05
        for name, (lower, upper) in limits.items()
    }

    print("\n--- OPTIMIZATION STARTED ---")
    print("Starting efficiency:", best_efficiency)

    for iteration in range(iterations):
        for variable in limits:
            step = steps[variable]

            derivative = calculate_derivative(
                variables, variable, step, limits
            )

            if derivative is None or derivative == 0:
                steps[variable] *= 0.5
                continue

            # vilken rikting som förbättrar effektivitet
            direction = 1 if derivative > 0 else -1

            candidate = variables.copy()
            lower, upper = limits[variable]

            candidate[variable] = max(
                lower,
                min(variables[variable] + direction * step, upper)
            )

            candidate_efficiency = calculate_efficiency_from_variables(
                candidate
            )

            # bara accpetera förbättringar
            if (candidate_efficiency is not None and candidate_efficiency > best_efficiency):

                variables = candidate
                best_efficiency = candidate_efficiency

            else:
                #om inga förbättringar minska steg
                steps[variable] *= 0.5

        print(
            f"Iteration {iteration + 1}: "
            f"Efficiency = {best_efficiency:.6f}%"
        )

    print("\n--- OPTIMIZATION FINISHED ---")
    print("Best efficiency:", best_efficiency)

    return {
        "optimized_variables": variables,
        "best_efficiency": best_efficiency
    }
