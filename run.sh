#!/bin/bash
# Makes the mesh and runs one simulation of the cylinder in the von Karman tunnel.
# How to use it:  ./run.sh            (the normal mesh)
#                 ./run.sh 0.7        (same, but with smaller cells)
# If a run gets stopped, the same command carries on from the last save.
# Load OpenFOAM first:  . /opt/openfoam14/etc/bashrc

# if anything goes wrong, stop right there
set -e

mesh=${1:-1}

# go to the folder this script is in. Every run gets its own folder
cd "$(dirname "$0")"
folder=${RUNS:-runs}/flat-mesh$mesh

# make the mesh, unless that's already done
if [ ! -e "$folder/mesh_done" ]; then
    rm -rf "$folder"
    mkdir -p "$folder"
    cp -r case/* "$folder"
    python3 make_mesh.py $mesh "$folder/cylinder.geo"
    python3 make_points.py "$folder/system/points"
    cd "$folder"
    # each step saves what it prints in a log file, handy when something breaks
    gmsh -3 -format msh2 cylinder.geo -o cylinder.msh > log.gmsh
    gmshToFoam cylinder.msh > log.gmshToFoam
    # gmsh doesn't know what a wall is, so tell OpenFOAM
    foamDictionary constant/polyMesh/boundary -entry entry0/body/type -set wall > log.boundary
    foamDictionary constant/polyMesh/boundary -entry entry0/front0/type -set empty >> log.boundary
    foamDictionary constant/polyMesh/boundary -entry entry0/back0/type -set empty >> log.boundary
    checkMesh > log.checkMesh
    # cut the mesh into 2 pieces, so 2 processor cores can share the work
    decomposePar > log.decomposePar
    rm cylinder.msh
    touch mesh_done
    cd - > /dev/null
fi

cd "$folder"
# solve the flow. This is the slow part. >> adds to the log if the run was stopped before
mpirun --bind-to none -np 2 foamRun -parallel >> log.foamRun
# glue the pieces back together
reconstructPar -latestTime > log.reconstructPar
foamPostProcess -solver incompressibleFluid -latestTime -funcs '(writeCellCentres vorticity)' > log.foamPostProcess
echo "$folder done"
