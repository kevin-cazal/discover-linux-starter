#!/bin/bash


# Generate subject
#

function gen_subject {
	MD=$1
	DIR=$(dirname $MD)
	DIR_HOST=$(realpath $DIR)
	YAML=$(basename -s .md $MD).yaml
	
	docker run -it -v $DIR_HOST:/$DIR 08e50e5a501b -y /$DIR/$YAML -d /$MD
}

gen_subject $PWD/Linux.md
mkdir resources/v86lab/home101
cp -rav resources/shell_rpg_engine resources/v86lab/home101
cp Linux_academy.pdf resources/v86lab/subject.pdf
cd resources/v86lab
./build.sh


