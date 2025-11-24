from importlib import reload
import src.loading
import src.material
import src.create_input_file
import src.parts.part_factories

reload(src.loading)
reload(src.create_input_file)
reload(src.material)
reload(src.parts.part_factories)


def create_input_file(config):
    # Define dimensions of the vessel
    geometry = config["geometry"]
    inner_radius = geometry["inner_radius"]
    length = geometry["length"]

    # material = src.material.PlyMaterial.T300_934()
    material = src.material.PlyMaterial(**config["material"])

    # Properties of the laminate
    orientations = geometry["ply_orientations"]
    ply_thickness = geometry["ply_thickness"]
    laminate = src.material.Layup(
        [
            src.material.Ply(material, orientation, ply_thickness)
            for orientation in orientations
        ],
    )

    loading = src.loading.Loading(**config["loading"])

    tube_type = src.parts.part_factories.TubeTypes.SOLID

    job_name = config["job_name"]

    model = src.create_input_file.create_input_file(
        inner_radius, length, laminate, material, loading, tube_type, job_name=job_name
    )

    return model


# End
