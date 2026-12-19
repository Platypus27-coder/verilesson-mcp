"""Registered exact problems for curated lesson topics."""
from fractions import Fraction
from math import comb, perm

import sympy as sp


from topics.science import SCIENCE_TASKS
from topics.tasks import Task


def _quadratic_intersection_x(b, c, m, k):
    delta = (b-m)**2 - 4*(c-k)
    if delta < 0:
        raise ValueError("This question requires a real intersection.")
    return (m-b+sp.sqrt(delta))/2


def _intersection_count(b, c, m, k):
    delta = (b-m)**2 - 4*(c-k)
    return 2 if delta > 0 else int(delta == 0)


TASKS = {
    **SCIENCE_TASKS,
    "function_value": Task(3, "Given f(x) = ({0})x + ({1}), find f({2}).",
                           lambda m,b,x: m*x+b, "Substitute {2} for x. Multiply by ({0}) and add ({1})."),
    "axis": Task(3, "Find the x-coordinate of the axis of symmetry of y = ({0})x² + ({1})x + ({2}).",
                 lambda a,b,c: Fraction(-b, 2*a), "For ax² + bx + c, the axis is x = −b/(2a). Substitute a = {0} and b = {1}."),
    "extreme_value": Task(3, "Find the extreme value of y = ({0})x² + ({1})x + ({2}). Give the y-coordinate.",
                           lambda a,b,c: c-Fraction(b*b,4*a), "Complete the square. The vertex has y-coordinate c − b²/(4a). Substitute ({2}) − ({1})²/(4 × ({0}))."),
    "quadratic_zero_count": Task(2, "How many x-axis intersections has y = x² + ({0})x + ({1})?",
                                 lambda b,c: _intersection_count(b,c,0,0),
                                 "Set y = 0. A positive discriminant gives two distinct intersections; zero gives one and a negative value gives none."),
    "cubic_derivative_value": Task(4, "For f(x) = ({0})x³ + ({1})x + ({2}), find f′({3}).",
                                   lambda a,b,c,x: 3*a*x*x+b,
                                   "Differentiate term by term to obtain f′(x) = 3({0})x² + ({1}). Substitute x = {3}.",
                                   valid=lambda a,b,c,x: a != 0),
    "cubic_tangent_intercept": Task(4, "Find the y-intercept of the tangent to y = ({0})x³ + ({1})x + ({2}) at x = {3}.",
                                     lambda a,b,c,x: c-2*a*x**3,
                                     "Find the point and slope m = 3({0})({3})² + ({1}). Subtract m × ({3}) from the curve’s y-value.",
                                     valid=lambda a,b,c,x: a != 0),
    "cubic_local_minimum": Task(2, "For f(x) = x³ − 3({0})²x + ({1}), find the local minimum value.",
                                lambda a,b: b-2*a**3,
                                "Set f′(x) = 3x² − 3({0})² to zero. Since f″(x) = 6x, the positive point x = {0} is a local minimum. Evaluate f there.",
                                valid=lambda a,b: a > 0),
    "remainder": Task(4, "Find the remainder when x³ + ({0})x² + ({1})x + ({2}) is divided by x − ({3}).",
                      lambda a,b,c,k: k**3+a*k*k+b*k+c, "By the remainder theorem, substitute x = {3} into the polynomial."),
    "factor_constant": Task(3, "Find c if x − ({2}) is a factor of x³ + ({0})x² + ({1})x + c.",
                            lambda a,b,k: -(k**3+a*k*k+b*k), "Set P({2}) = 0. Find the sum of the known terms and take its opposite to find c."),
    "quotient_value": Task(4, "Divide x³ + ({0})x² + ({1})x + ({2}) by x − ({3}). What is the constant term of the quotient?",
                           lambda a,b,c,k: b+k*(a+k), "Synthetic division gives quotient coefficients 1, a + k, b + k(a + k). Use a = {0}, b = {1}, k = {3}."),
    "intersection_count": Task(4, "How many points are common to y = x² + ({0})x + ({1}) and y = ({2})x + ({3})?",
                               _intersection_count, "Equate the two y-values. Use the sign of the resulting quadratic discriminant to count real intersections."),
    "intersection_x": Task(4, "Find the greatest real x at an intersection of y = x² + ({0})x + ({1}) and y = ({2})x + ({3}).",
                           _quadratic_intersection_x, "Set the right sides equal, solve the quadratic and keep the greater x-value."),
    "intersection_y": Task(4, "When y = x² + ({0})x + ({1}) meets y = ({2})x + ({3}), give y at the greatest real x.",
                           lambda b,c,m,k: m*_quadratic_intersection_x(b,c,m,k)+k,
                           "Find the greater intersection x from the quadratic, then substitute it into the line."),
    "direct_variation": Task(3, "y varies directly with x. When x = {0}, y = {1}. Find y at x = {2}.",
                              lambda x,y,t: Fraction(y*t,x), "Find the constant k = {1}/{0} in y = kx, then multiply by {2}."),
    "inverse_variation": Task(3, "y varies inversely with x. When x = {0}, y = {1}. Find y at x = {2}.",
                               lambda x,y,t: Fraction(x*y,t), "The product xy stays constant. Divide {0} × {1} by {2}."),
    "joint_variation": Task(4, "z is proportional to xy. At x = {0} and y = {1}, z = {2}. Find z if x changes to {3} and y doubles.",
                             lambda x,y,z,t: Fraction(2*z*t,x),
                             "Multiplying x by {3}/{0} and y by 2 multiplies z by the product of those factors."),
    "compound_interval": Task(3, "Solve {0} ≤ ({1})x < {2}. Give the full condition on x.",
                               lambda l,m,u: (sp.Interval.Ropen(sp.Rational(l,m),sp.Rational(u,m)) if m>0
                                               else sp.Interval.Lopen(sp.Rational(u,m),sp.Rational(l,m))),
                               "Divide all three parts by ({1}). Reverse both signs if the divisor is negative.", True),
    "quadratic_inside": Task(2, "Solve (x − ({0}))(x − ({1})) ≤ 0. Give the full condition on x.",
                              lambda a,b: sp.Interval(min(a,b),max(a,b)),
                              "The product is negative between the roots and zero at both endpoints.", True),
    "quadratic_outside": Task(2, "Solve (x − ({0}))(x − ({1})) > 0. Give the full condition on x.",
                               lambda a,b: sp.Union(sp.Interval.open(-sp.oo,min(a,b)),sp.Interval.open(max(a,b),sp.oo)),
                               "The factors have the same sign outside the roots. Exclude the endpoints.", True),
    "vertical_shift": Task(2, "If f(2) = {0} and g(x) = f(x) + ({1}), find g(2).",
                            lambda y,k: y+k, "A vertical shift changes the output. Add ({1}) to ({0})."),
    "horizontal_shift": Task(2, "If f({0}) = 0 and g(x) = f(x + ({1})), which x makes g(x) zero using this root?",
                              lambda a,k: a-k, "Set x + ({1}) equal to the given root ({0}) and isolate x."),
    "output_scale": Task(3, "If f({0}) = {1} and g(x) = ({2})f(x), find g({0}).",
                           lambda x,y,k: k*y, "The input stays {0}. Multiply its output ({1}) by ({2})."),
    "inscribed_angle": Task(1, "The central angle for an arc is {0}°. Find the angle subtended by the same arc at the circumference.",
                              lambda a: Fraction(a,2), "The inscribed angle is half the central angle for the same arc."),
    "cyclic_opposite": Task(1, "One interior angle of a cyclic quadrilateral is {0}°. Find its opposite angle.",
                             lambda a: 180-a, "Opposite interior angles add to 180°. Subtract {0}° from 180°."),
    "chord_length": Task(2, "A chord of a circle of radius {0} is {1} units from the centre. Find the chord length.",
                          lambda r,d: 2*sp.sqrt(r*r-d*d),
                          "The perpendicular bisects the chord. Use Pythagoras with hypotenuse {0} and leg {1}, then double."),
    "locus_vertical": Task(2, "Find the greater x-coordinate of the points at distance {1} from the vertical line x = {0}.",
                            lambda x,d: x+d, "Shift the original vertical line to both sides by {1}. Use the right-hand line."),
    "locus_midpoint": Task(3, "Points A and B are ({0}, {2}) and ({1}, {2}). Find x on their perpendicular bisector.",
                            lambda a,b,y: Fraction(a+b,2), "The bisector is vertical and goes through the midpoint. Average the two x-coordinates."),
    "locus_radius": Task(3, "A point stays {2} units from ({0}, {1}). Find the squared radius of its locus.",
                          lambda h,k,r: r*r, "Every point is the same distance from the centre. Square that distance."),
    "slope": Task(4, "Find the slope through ({0}, {1}) and ({2}, {3}).",
                  lambda x, y, u, v: Fraction(v-y, u-x), "The vertical change is ({3}) − ({1}). The horizontal change is ({2}) − ({0}). Divide the changes."),
    "line_value": Task(3, "For y = ({0})x + ({1}), find y when x = {2}.",
                       lambda m, b, x: m*x+b, "Substitute x = {2}. Multiply ({0}) × ({2}) and add ({1})."),
    "line_intercept": Task(2, "Find the x-intercept of y = ({0})x + ({1}). Give its x-coordinate.",
                           lambda m, b: Fraction(-b, m), "Set ({0})x + ({1}) = 0. Subtract ({1}), then divide by ({0})."),
    "arithmetic_term": Task(3, "An arithmetic sequence starts at {0} with difference {1}. Find term {2}.",
                            lambda a, d, n: a+(n-1)*d, "Use a + (n − 1)d. Substitute {0} + ({2} − 1) × ({1})."),
    "geometric_term": Task(3, "A geometric sequence starts at {0} with ratio {1}. Find term {2}.",
                           lambda a, r, n: a*r**(n-1), "Use a × rⁿ⁻¹. Substitute {0} × ({1})^({2} − 1)."),
    "arithmetic_sum": Task(3, "An arithmetic sequence starts at {0} with difference {1}. Sum the first {2} terms.",
                           lambda a, d, n: Fraction(n*(2*a+(n-1)*d), 2), "The last term is {0} + ({2} − 1) × ({1}). Average it with {0}, then multiply by {2}."),
    "exponent": Task(2, "Solve {0}^x = {1}. Give x.",
                     lambda b, y: sp.log(y,b), "Write {1} as a power of {0}. The exponent is x."),
    "logarithm": Task(2, "Evaluate log base {0} of {1}.",
                      lambda b, y: sp.log(y,b), "Write {1} as a power of {0}. The exponent is the logarithm."),
    "exponential_shift": Task(3, "Solve {0}^(x + ({2})) = {1}. Give x.",
                              lambda b,y,k: sp.log(y,b)-k, "Write {1} as a power of {0}. Equate this exponent to x + ({2}), then subtract ({2})."),
    "circle_radius": Task(3, "Find the radius of (x − ({0}))² + (y − ({1}))² = {2}.",
                          lambda x,y,r2: sp.sqrt(r2), "The squared radius is {2}. Take its positive square root."),
    "circle_height": Task(2, "On x² + y² = {0}, find the positive y when x = {1}.",
                          lambda r2,x: sp.sqrt(r2-x*x), "Set y² = {0} − ({1})² and take the positive square root."),
    "radius_squared": Task(4, "A circle centred at ({0}, {1}) goes through ({2}, {3}). Find its squared radius.",
                           lambda x,y,u,v: (u-x)**2+(v-y)**2, "Use ({2} − {0})² + ({3} − {1})², the sum of the squared coordinate differences."),
    "sine": Task(1, "Give the exact value of sin({0}°).",
                 lambda a: sp.sin(sp.pi*a/180), "Locate {0}° on the unit circle. Use the reference angle for the magnitude and the vertical coordinate for the sign."),
    "cosine": Task(1, "Give the exact value of cos({0}°).",
                   lambda a: sp.cos(sp.pi*a/180), "Locate {0}° on the unit circle. Use the reference angle for the magnitude and the horizontal coordinate for the sign."),
    "triangle_area": Task(3, "Two triangle sides are {0} and {1}. The included angle is {2}°. Find the exact area.",
                          lambda a,b,t: a*b*sp.sin(sp.pi*t/180)/2, "Use ½ × {0} × {1} × sin({2}°). Multiply the two sides and the included-angle sine, then halve."),
    "combination": Task(2, "How many unordered groups of {1} can you choose from {0} distinct people?",
                        comb, "Start with {1} successive choices from {0} people. Divide by {1}! to remove duplicate orderings."),
    "permutation": Task(2, "How many ordered lists of {1} can you make from {0} distinct cards without repetition?",
                        perm, "Start with {0} choices. Reduce the choices by one per position, then multiply the first {1} counts."),
    "count_product": Task(3, "Choose one of {0} drinks, one of {1} snacks and one of {2} desserts. How many menus?",
                          lambda a,b,c: a*b*c, "For each drink there are {1} snacks and {2} desserts. Multiply {0} × {1} × {2}."),
    "prob_both": Task(2, "Two independent events have probabilities {0}/10 and {1}/10. Find the probability of both.",
                      lambda a,b: Fraction(a*b,100), "Independence gives ({0}/10) × ({1}/10). Multiply and simplify the fraction."),
    "prob_union": Task(3, "P(A) = {0}/10, P(B) = {1}/10 and P(A ∩ B) = {2}/10. Find P(A ∪ B).",
                       lambda a,b,c: Fraction(a+b-c,10), "The sum counts the overlap twice. Calculate ({0} + {1} − {2}) / 10."),
    "prob_given": Task(2, "P(A ∩ B) = {0}/10 and P(B) = {1}/10. Find P(A given B).",
                       lambda a,b: Fraction(a,b), "Use P(A ∩ B) / P(B). Substitute ({0}/10) / ({1}/10) and simplify."),
    "range": Task(4, "Find the range of the data {0}, {1}, {2}, {3}.",
                  lambda *data: max(data)-min(data), "Find the smallest and largest of {0}, {1}, {2}, {3}. Subtract the smallest from the largest."),
    "iqr": Task(2, "The lower quartile is {0} and upper quartile is {1}. Find the interquartile range.",
                lambda a,b: b-a, "Subtract Q1 = {0} from Q3 = {1}."),
    "population_sd": Task(4, "Find the exact population standard deviation of {0}, {1}, {2}, {3}.",
                          lambda *data: sp.sqrt(sum((v-sp.Rational(sum(data),4))**2 for v in data)/4),
                          "First average {0}, {1}, {2}, {3}. Square each difference from that mean. Average the four squares and take the square root."),
    "speed": Task(2, "A runner covers {0} m in {1} s. Give the average speed in m/s.",
                  lambda s,t: Fraction(s,t), "Use distance ÷ time. Divide {0} m by {1} s to obtain m/s."),
    "distance": Task(2, "A cyclist moves at {0} m/s for {1} s. Give the distance in m.",
                     lambda v,t: v*t, "Use speed × time. Multiply {0} m/s by {1} s to obtain metres."),
    "acceleration": Task(3, "Velocity changes from {0} to {1} m/s in {2} s. Give the average acceleration in m/s².",
                         lambda u,v,t: Fraction(v-u,t), "Subtract the initial velocity from the final velocity. Evaluate ({1} − {0}) / {2} in m/s²."),
}


def evaluate_task(parameters):
    """Return a stem and exact result for an integer tuple in a registered skill."""
    skill = parameters.get("skill")
    task = TASKS.get(skill)
    if task is None:
        raise ValueError("Unknown assessment skill.")
    keys = [f"n{i}" for i in range(1, task.arity + 1)]
    if set(parameters) != {"skill", *keys}:
        raise ValueError("Unexpected assessment parameters.")
    values = [parameters[k] for k in keys]
    if any(type(v) is not int or abs(v) > 1000 for v in values):
        raise ValueError("Expected bounded integer parameters.")
    if task.valid and not task.valid(*values):
        raise ValueError("Inputs are outside the registered problem domain.")
    a, b, c, *_ = (values + [None] * 3)
    if (skill in {"axis", "extreme_value", "direct_variation", "joint_variation"} and a == 0
            or skill == "joint_variation" and b == 0
            or skill == "inverse_variation" and (a == 0 or c == 0)
            or skill == "compound_interval" and (a >= c or b == 0)
            or skill in {"quadratic_inside", "quadratic_outside", "locus_midpoint"} and a == b
            or skill == "inscribed_angle" and not 0 < a < 360
            or skill == "cyclic_opposite" and not 0 < a < 180
            or skill == "chord_length" and not 0 <= b < a
            or skill == "locus_vertical" and b <= 0 or skill == "locus_radius" and c <= 0):
        raise ValueError("Inputs are outside the registered problem domain.")
    if skill in {"arithmetic_term", "geometric_term", "arithmetic_sum"} and not 1 <= c <= 20:
        raise ValueError("Term index outside the lesson range.")
    if skill in {"exponent", "logarithm", "exponential_shift"} and (a < 2 or b < 1):
        raise ValueError("Invalid base or argument.")
    if skill in {"permutation", "combination"} and not 0 <= b <= a <= 20:
        raise ValueError("Invalid number of choices.")
    if skill == "count_product" and min(values) <= 0:
        raise ValueError("There must be at least one choice at each step.")
    if skill == "prob_both" and not all(0 <= v <= 10 for v in values):
        raise ValueError("Probability outside [0,1].")
    if skill == "prob_given" and not 0 <= a <= b <= 10:
        raise ValueError("Invalid conditional probability.")
    if skill == "prob_union" and not (0 <= c <= min(a,b) and max(a,b) <= 10 and a+b-c <= 10):
        raise ValueError("Invalid overlap.")
    if skill == "iqr" and b < a:
        raise ValueError("Quartiles must be ordered.")
    if (skill == "speed" and (a < 0 or b <= 0)
            or skill == "distance" and min(values) < 0
            or skill == "acceleration" and c <= 0):
        raise ValueError("Invalid motion inputs.")
    if (skill == "circle_radius" and c <= 0 or skill == "circle_height" and a <= b*b
            or skill == "radius_squared" and values[:2] == values[2:]
            or skill == "triangle_area" and (min(a,b) <= 0 or not 0 < c < 180)):
        raise ValueError("Invalid shape dimensions.")
    result = sp.sympify(task.compute(*values))  # Only receives numbers from registered Python functions.
    if not task.condition and (result.is_real is not True or result.is_finite is not True or result.has(sp.log)):
        raise ValueError("Expected a finite exact answer in the supported format.")
    display = task.display(*values) if task.display else values
    return task.question.format(*display), result, task.method.format(*display)


def format_answer(result):
    if isinstance(result, sp.Union):
        return " or ".join(format_answer(part) for part in result.args)
    if isinstance(result, sp.Interval):
        parts = []
        if result.start != -sp.oo:
            parts.append(f"x {'>' if result.left_open else '>='} {result.start}")
        if result.end != sp.oo:
            parts.append(f"x {'<' if result.right_open else '<='} {result.end}")
        return " and ".join(parts) or "all real numbers"
    return str(result)
