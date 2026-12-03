from drafter import *
from dataclasses import dataclass
import matplotlib.pyplot as plt
import math

set_website_title("Tornado Favorability Assessment")
set_site_information(
    author="Julia Blanchard",
    description="Input weather conditions to calculate storm relative helicity, dew point,\n"
    "and assess the location to determine the likelihood of a tornado forming.",
    sources="Drafter Documentation",
    planning=[""],
    links=[]
)

hide_debug_information()
set_website_framed(False)

@dataclass
class SRH:
    uv_upper: list[float] #(the first value in the list is west/east and the second is north/south)
    uv_lower: list[float] #(the first value in the list is west/east and the second is north/south)
    upper_alt: int
    lower_alt: int
    storm_u: float
    storm_v: float
    
@dataclass
class outside_conditions:
    humidity: float
    location: str
    temperature: float

@dataclass
class State:
    srh_conditions: list[SRH]
    weather: outside_conditions
    likelihood_scale: str
    tornado_risk: str

@route
def index(state: State) -> Page:
    """
    Initial page for the website, gives the user an option between a thunderstorm and a supercell.
    
    Args:
        state: the State dataclass attributes
        
    Returns:
        Page: the initial page for the site
    """
    return Page(state, [
        "What conditions create favorability for a tornado?" + "\n" + "Click Thunderstorm or Supercell to find out:" + "\n",
        Button("Thunderstorm", "initial_storm"),
        Button("Supercell", "initial_supercell"),
    ])
        
@route
def initial_storm(state: State) -> Page:
    """
    If the user clicks thunderstorm on the initial page, initial_storm directs them to
    an informative page and gives an option to go back.
    
    Args:
        state (State): the initial state
        
    Returns:
        Page: shows an informative page and redirects the user to go back to the index page.
    """
    return Page(state, [
        "Tornados form out of intensified thunderstorms, supercells, that experience rotation." + "\n",
        "Go Back and click Supercell to learn more!\n",
        Button("Go Back", "index"),
    ])
@route
def initial_supercell(state: State) -> Page:
    """
    Once the user clicks supercell on the initial page, they will be redirected to this page to begin
    input conditions for helicity.
    
    Args:
        state (State): the initial state
        
    Returns:
        Page: explains the input process and directs them to a text box.
    """
    return Page(state, [
        "There are many factors that play into the conditions of a supercell!\n",
        "You will be prompted through a set of input conditions to determine the\n",
        "storm relative helicity.\n",
        "The lower and upper altitude values should be a single digit number in kilometers, EX: 3 kilometers (ENTER 3) = 10,000 ft.\n",
        "Enter the lower altitude:\n",
        "Hint: the lower altitude is typically 0.\n",
        TextBox("lower_altitude", 0),
        Button("Enter Lower", "enter_lower"),
        Button("Go Back", "index"),
    ])

@route
def enter_lower(state: State, lower_altitude: int) -> Page:
    """
    Takes in the user's number for lower altitude, stores it in the state, and
    directs to the upper altitude text box page.
    
    Args:
        state (State): the initial state
        lower_altitude (int): the user's lower altitude value
        
    Returns:
        Page: directs the user to input the upper altitude number.
    """
    state.srh_conditions[-1].lower_alt = lower_altitude
    return Page(state, [
        "Enter the upper altitude:\n",
        TextBox("upper_altitude", 0),
        Button("Enter", "enter_upper"),
    ])

@route
def enter_upper(state: State, upper_altitude: int) -> Page:
    """
    Takes in the user's number for the upper altitude, stores it in the state, and
    directs to the upper west and east velocity page.
    
    Args:
        state (State): the initial state
        upper_altitude (int): the user's upper altitude value
        
    Returns:
        Page: directs the user to enter the upper west and east velocity value.
    """
    state.srh_conditions[-1].upper_alt = upper_altitude
    return Page(state, [
        "Great! Now we need to know the wind velocity conditions.\n",
        "What is the upper wind velocity west/east? The input should be a decimal.\n",
        "(Can be negative or positive)\n",
        TextBox("upper_west_east_velocity", 0.0),
        Button("Enter", "enter_upper_WEV"),
    ])

@route
def enter_upper_WEV(state: State, upper_west_east_velocity: float) -> Page:
    """
    Takes in the user's upper west and east velocity value, stores it in the state, and
    directs the user to input the upper north and south velocity.
    
    Args:
        state (State): the initial state
        upper_west_east_velocity (float): the user's upper west and east velocity value
        
    Returns:
        Page: directs the user to input the upper north and south velocity value.
    """
    state.srh_conditions[-1].uv_upper[0] = upper_west_east_velocity
    return Page(state, [
        "What is the upper wind velocity north/south?\n",
        TextBox("upper_north_south_velocity", 0.0),
        Button("Enter", "enter_upper_NSV"),
    ])

@route
def enter_upper_NSV(state: State, upper_north_south_velocity: float) -> Page:
    """
    Takes in the user's upper north and south velocity value, stores it in the state, and
    directs the user to input the lower west and east velocity value.
    
    Args:
        state (State): the initial state
        upper_north_south_velocity (float): the user's upper north and south velocity value
        
    Returns:
        Page: directs the user to input the lower east and west velocity value.
    """
    state.srh_conditions[-1].uv_upper[1] = upper_north_south_velocity
    return Page(state, [
        "What is the lower west/east velocity\n",
        TextBox("lower_west_east_velocity", 0.0),
        Button("Enter", "enter_lower_WEV"),
    ])

@route
def enter_lower_WEV(state: State, lower_west_east_velocity: float) -> Page:
    """
    Takes in the user's lower west and east velocity value, stores it in the state, and
    directs the user to input the lower north and south velocity value.
    
    Args:
        state (State): the initial state
        lower_west_east_velocity (float): the user's lower west and east velocity value
        
    Returns:
        Page: directs the user to input the lower north and south velocity value.
    """
    state.srh_conditions[-1].uv_lower[0] = lower_west_east_velocity
    return Page(state, [
        "What is the lower north/south velocity?\n",
        TextBox("lower_north_south_velocity", 0.0),
        Button("Enter", "enter_lower_NSV"),
    ])

@route
def enter_lower_NSV(state: State, lower_north_south_velocity: float) -> Page:
    """
    Takes in the user's lower north and south velocity value, stores it in the state, and
    directs the user to the storm motion page.
    
    Args:
        state (State): the initial state
        lower_north_south_velocity (float): the user's lower north and south velocity value
        
    Returns:
        Page: directs the user to the storm motion page.
    """
    state.srh_conditions[-1].uv_lower[1] = lower_north_south_velocity
    return Page(state, [
        "Great! Now we need to collect the storm motion for west/east and north/south.",
        "What's the motion of the storm horizontally (west/east)? Enter a negative or positive decimal.",
        TextBox("west_east_motion", 0.0),
        Button("Enter", "enter_west_east_motion"),
    ])

@route
def enter_west_east_motion(state: State, west_east_motion: float ) -> Page:
    """
    Takes in the user's west and east storm motion, stores it in the state, and
    directs the user to the north and south storm motion page.
    
    Args:
        state (State): the initial state
        west_east_motion: the user's west and east motion value
        
    Returns:
        Page: directs the user to enter the north and south storm motion.
    """
    state.srh_conditions[-1].storm_u = west_east_motion
    return Page(state, [
        "What is the storm motion vertically (north/south)?\n",
        TextBox("north_south_motion", 0.0),
        Button("Enter", "enter_north_south_motion"),
    ])

@route
def enter_north_south_motion(state: State, north_south_motion: float) -> Page:
    """
    Takes in the the user's north and south storm motion value, stores it in the state, and
    directs the user to view their calculated storm relative helicity value.
    
    Args:
        state (State): the initial state
        north_south_motion (float): the user's north and south storm motion value
        
    Returns:
        Page: directs the user to view their calculated storm relative helicity and
        compare their results to real values.
    """
    state.srh_conditions[-1].storm_v = north_south_motion
    return Page(state, [
        "Now we have satisfied all the variables needed to calculate the storm relative helicity!\n",
        "Click Calculate to reveal your storm's helicity!\n",
        Button("Calculate", "calculate_SRH"),
    ])

def calculate_srh(conditions: SRH) -> float:
    """
    Takes in the state storm relative helicity conditions, computes the storm relative helicity, and
    returns the value as a float.
    
    Args:
        conditions (SRH): the previous input values stored in the state from the user
        
    Returns:
        float: the calculated storm relative helicity that indicates whether or not a tornado forming
        is likely.
    """
    #u represents east and west winds
    #v represents north and south winds
    u_average = (conditions.uv_upper[0] + conditions.uv_lower[0]) / 2
    v_average = (conditions.uv_upper[1] + conditions.uv_lower[1]) / 2

    change_u = conditions.uv_upper[0] - conditions.uv_lower[0]
    change_v = conditions.uv_upper[1] - conditions.uv_lower[1]

    #General formula for forecasting in calculating the storm relative helicity that would traditionally
    #use u and v as variables. Without knowing each existing variable, the equation is originally integrable,
    #a calculus 1 concept. It would be too complicated to calculate all of these variables, and the user would
    #then need to also understand meteorological concepts in equations, which would require too many inputs.
    
    storm_relative_helicity = ((u_average - conditions.storm_u) * change_v
                               - (v_average - conditions.storm_v) * change_u)
    return storm_relative_helicity

def compare_srh_risk(srh_value: float) -> str:
    """
    Compares the user's calculated SRH value with previous SRH values and meteorological standards, and
    determines whether the risk is low, moderate, or high.
    
    Args:
        srh_value (float): the user's calculated srh value.
        
    Returns:
        str: a phrase for the likelihood of a tornado forming based off of SRH standard values.
    """
    if srh_value <= 50.0:
        return "low risk"
    if 50 < srh_value <= 70:
        return "moderate risk"
    if 70 < srh_value < 100:
        return "intermediate risk"
    if srh_value >= 100:
        return "high risk"

@route
def calculate_SRH(state: State) -> Page:
    """
    Takes in the comparison phrase for the user's calculated srh value, stores it in the state,
    presents the scale and value to the user, and then directs the user to compare their data on a graph.
    
    Args:
        state (State): the initial state, regarding the likelihood scale
        
    Returns:
        Page: directs the user to compare the data on a graph.
    """
    result = calculate_srh(state.srh_conditions[-1])
    risk = compare_srh_risk(result)
    
    state.likelihood_scale = risk
    
    return Page(state, [
        "The storm relative helicity is: \n",
        str(round(result, 2)) + "m²/s²\n",
        "Your SRH value indicates " + risk + " for the formation of a tornado.\n",
        "Compare your data with real SRH values from past tornadoes: \n",
        Button("Compare Data", "compare_plot_data"),
    ])

@route
def compare_plot_data(state: State) -> Page:
    """
    Takes in the user's SRH value and plots it on a bar graph with the real SRH values of previous
    tornadoes, and the directs the user to add more conditions.
    
    Args:
        state (State): the initial state
        
    Returns:
        Page: presents the bar graph and directs the user to add more conditions.
    """
    values = [272.0, 156.0, 338.0]

    locations = [
        "Butler County",
        "Moore",
        "Bridge Creek-Moore"
    ]

    for index, conditions in enumerate(state.srh_conditions):
        result = calculate_srh(conditions)
        values.append(result)
        locations.append("Storm " + str(index + 1))

    plt.bar(locations, values)
    plt.xlabel("Storm")
    plt.ylabel("SRH (m²/s²)")
    plt.title("Comparing Storm Relative Helicity")
    plt.xticks(rotation=15)
    
    return Page(state, [
        "On the graph below, your SRH value is compared with SRH values of real tornadoes\n",
        "that occurred in Butler County, Missouri, Moore, Oklahoma, and Bridge Creek–Moore, Oklahoma.\n",
        "Its important to note that just because an SRH value is large, does not mean the tornado will\n",
        "also be large. It is just a measurement on the possibility of one forming. We will need to add\n",
        "some more conditions.\n",
        MatPlotLibPlot(),
        Button("Add More Conditions", "get_dew_point_measurements"),
    ])

@route
def get_dew_point_measurements(state: State) -> Page:
    """
    Directs the user to input more conditions to calculate the dew point.
    
    Args:
        state (State): the initial state, regarding the outside conditions
        
    Returns:
        Page: directs the user to input the temperature and humidity in celsius.
    """
    return Page(state, [
        "Let's find three more conditions to narrow down the likelihood of a tornado forming!\n",
        "We will calculate the dew point by taking the temperature and the humidity of the\n",
        "outside conditions. In addition, we will take a general geographic location.\n",
        "Inputs will be calculated in Celsius.\n",
        "\n",
        "What is the temperature: ",
        TextBox("temperature", 0.0),
        "What is the humidity: ",
        TextBox("humidity", 0.0),
        Button("Calculate", "use_dew_point"),
    ])

def calculate_dew_point(temperature: float, humidity: float) -> float:
    """
    Takes in the user's temperature and humidity values and calculates the dew point.
    
    Args:
        temperature (float): the user's temperature value in celsius
        humidity (float): the user's humidity value in celsius
        
    Returns:
        float: the calculated dew point for the storm.
    """
    a = 17.625
    b = 243.04
    alpha = math.log(humidity / 100) + (a * temperature) / (b + temperature)
    dew_point = (b * alpha) / (a - alpha)
    return dew_point

def compare_dew_point(dew_point: float) -> str:
    """
    Takes in the calculated dew point and compares it with meteorological indicators
    to determine whether or not a favorable value is produced.
    
    Args:
        dew_point (float): the user's calculated dew point
        
    Returns:
        str: a phrase corresponding to the favorability of a tornado forming depending on
        dew point conditions.
    """
    if dew_point <= 13:
        return "unfavorable and not likely"
    if 13 < dew_point < 17:
        return "generally favorable and possibly likely"
    if dew_point >= 17:
        return "favorable and likely"
    else:
        return "unfavorable"

@route
def use_dew_point(state: State, temperature: float, humidity: float) -> Page:
    """
    Takes in the temperature and the humidity values and presents the information to the user in written
    form, then directs the user to add a location.
    
    Args:
        state (State): the initial state
        temperature (float): the user's temperature value in celsius
        humidity (float): the user's humidity value in celsius
        
    Returns:
        Page: presents the dew point information and directs the user to add a location.
    """
    state.weather.temperature = temperature
    state.weather.humidity = humidity
    
    result = calculate_dew_point(temperature, humidity)
    risk = compare_dew_point(result)

    state.tornado_risk = risk
    
    return Page(state, [
        "The calculated dew point is: ",
        str(round(result, 2)) + "°C\n",
        "The dew point is ",
        compare_dew_point(result),
        "for the formation of a tornado.\n",
        Button("Add Location", "enter_location"),
    ])

@route
def enter_location(state: State) -> Page:
    """
    Presents the final indicator to the user and directs them to enter a geographic
    location.
    
    Args:
        state (State): the initial state
        
    Returns:
        Page: directs the user to enter a location.
    """
    return Page(state, ["Finally, enter one of these general geographical locations: \n",
        "North, East, South, West \n",
        TextBox("location", ""),
        Button("Enter", "get_location"),
    ])
    
def compare_locations(location: str) -> str:
    """
    Takes in the user's location and evaluates it's favorability for a tornado.
    
    Args:
        location (str): the user's location from the previous input
        
    Returns:
        str: a phrase corresponding with the evaluated condition/location.
    """
    if location == "North":
        return "unfavorable"
    if location == "East":
        return "potentially favorable if closer to the south"
    if location == "West":
        return "potentially favorable if not far west"
    if location == "South":
        return "favorable"
    else:
        return "Not Valid"

@route
def get_location(state: State, location: str) -> Page:
    """
    Presents the storm location information to the user and directs them to look at the
    overall results.
    
    Args:
        state (State): the initial state
        location (str): the user's input location
    
    Returns:
        Page: presents the location information and directs the user to look at the results.
    """
    state.weather.location = location
    result = compare_locations(location)
    
    return Page(state, [
        "Your storm's location is ",
        result,
        "for the formation of a tornado.\n",
        "Look at the overall results!\n",
        Button("Overall Results", "retrieve_overall"),
    ])

@route
def retrieve_overall(state: State) -> Page:
    """
    Takes in the state with all of the user's input information and conditions and presents
    it all on the same page.
    
    Args:
        state (State): the initial state after all the information has been stored
        
    Returns:
        Page: displays all of the user's conditions and information, displays the varied favorability,
        and allows for the user to add another storm to loop through the SRH dataclass again. 
    """
    # Calculate SRH
    srh_results = []
    srh_assessments = []

    for index, conditions in enumerate(state.srh_conditions):
        result = calculate_srh(conditions)
        srh_results.append(result)

        assessment = compare_srh_risk(result)
        srh_assessments.append(assessment)

    # Calculate dew point
    dew_point = calculate_dew_point(
        state.weather.temperature,
        state.weather.humidity
    )
    dew_point_assessment = compare_dew_point(dew_point)

    # Calculate location
    location_assessment = compare_locations(state.weather.location)

    # Create results to display
    display_results = [
        "OVERALL RESULTS\n",
        "--------------------------\n",
    ]

    for index, result in enumerate(srh_results):
        display_results.append("Storm " + str(index + 1) + ":\n")
        display_results.append("Storm Relative Helicity:\n")
        display_results.append(str(round(result, 2)) + " m²/s²\n")
        display_results.append("SRH Assessment: ")
        display_results.append(srh_assessments[index])
        display_results.append("\n\n")

    display_results.extend([
        "Dew Point:\n",
        str(round(dew_point, 2)) + "°C\n",
        "Dew Point Assessment: ",
        dew_point_assessment,
        "\n\n",
        "Location:\n",
        state.weather.location,
        "\n",
        "Location Assessment: ",
        location_assessment,
        "\n\n",
        "These are environmental indicators, not a prediction "
        "that a tornado will form.\n\n",
        "Add another set of storm conditions to calculate a new helicity!\n",
        Button("Add Storm", "add_storm"),
    ])

    return Page(state, display_results)

@route
def add_storm(state: State) -> Page:
    """
    Allows the user to add another storm as many times as they want and compare their different data
    results with one another.
    
    Args:
        state (State): the initial state, including the first/previous set of storm conditions
        
    Returns:
        Page: Displays the final information after looping through all of the conditions again.
    """
    state.srh_conditions.append(
        SRH([0.0, 0.0], [0.0, 0.0], 0, 0, 0.0, 0.0)
    )

    return Page(state, [
        "Enter the conditions for your new storm.",
        TextBox("lower_altitude", 0),
        Button("Enter Lower", "enter_lower")
    ])
        
if __name__ == "__main__":
    start_server(State(
    [SRH([0.0, 0.0], [0.0, 0.0], 0, 0, 0.0, 0.0)],
    outside_conditions(0.0, "", 0.0),
    "",
    ""
))
