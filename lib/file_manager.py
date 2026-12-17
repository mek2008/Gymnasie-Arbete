
import json
import datetime
import os

current_date = datetime.datetime.now()

def get_manager():
    if os.path.exists("Manager.json"):
        with open("Manager.json", "r") as file:
            return json.load(file)

    else:
        print("manager not found, new one generated")
        manager_dump = {
            "test_count": 0,
            "best_tests_number": [0, 0, 0, 0, 0]
        }
        with open("Manager.json", "w") as file:
            json.dump(manager_dump, file, indent=4)

        return manager_dump



def update_manager(result):

    with open("Manager.json", "r") as file:
        manager = json.load(file)

    manager["test_count"] += 1

    # spara och placera i rankning om den är kalyklerad
    calculated = result.get("calculated_variables")

    if calculated is not None and "efficiency" in calculated:

        efficiency = calculated["efficiency"]

        for i in range(len(manager["best_tests_number"])):

            current = manager["best_tests_number"][i]

            if isinstance(current, int):
                if efficiency > current:
                    manager["best_tests_number"].insert(i, result)
                    manager["best_tests_number"].pop()
                    break

            elif efficiency > current["calculated_variables"]["efficiency"]:
                manager["best_tests_number"].insert(i, result)
                manager["best_tests_number"].pop()
                break

    with open("Manager.json", "w") as file:
        json.dump(manager, file, indent=4)



def save_file(json_data, name):
    if name == "":
        file_name = "test---" + str(current_date) + ".json"
        file_name = file_name.replace(" ", "---")
        file_name = file_name.replace(":", "-")

        with open(file_name, "w") as file:
            json.dump(json_data, file, indent=4)
    else:
        with open(name, "w") as file:
            json.dump(json_data, file, indent=4)
