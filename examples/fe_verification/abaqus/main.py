from importlib import reload

from . import create_input_file
from . import extract_data
from . import settings
from . import settings_loading_inner
from . import settings_loading_outer

reload(create_input_file)
reload(extract_data)
reload(settings)
reload(settings_loading_outer)


def main():

    # This can be changed to switch between the inner and the outer vessels
    loading = settings_loading_outer.LOADING

    # Group the settings
    config = {"job_name": "Job"}
    config["geometry"] = settings.GEOMETRY
    config["material"] = settings.MATERIAL
    config["loading"] = loading

    # Create model and input file
    model = create_input_file.create_input_file(config)

    # Submit job
    model.job.submit()
    model.job.waitForCompletion()

    # Extract data to csv
    extract_data.extract_data(config)


if __name__ == "__main__":
    main()

# End