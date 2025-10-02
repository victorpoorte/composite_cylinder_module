This "module" is used to model the thick walled pressure vessel in Abaqus. 

The create_input_file creates the abaqus input file, then the main file runs the analysis. Once completed, the extract_data file extracts the required data from the odb file.

Mainly two analysis have been done: inner vessel and outer vessel.
The loading conditions of the inner vessel are those characteristic for a cryo-compressed vessel, with additional axial loading.
The loading of the outer vessel is with an outer pressure of 2 bar. 

There is a main settings file with config for the main function, then there are two settings_loading_* files for the inner and outer loading conditions. These can be loaded in the main file and run with Abaqus python to run the simulation. 

The loading conditions must be altered manually in the main file.

Naturally one can alter the loading and geometry as desired.