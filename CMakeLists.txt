cmake_minimum_required(VERSION 4.0)

project(CadAI)

# set(CMAKE_MAKE_PROGRAM "C:/Qt/Tools/mingw1120_64/bin/mingw32-make.exe")
# set(CMAKE_C_COMPILER "C:/Qt/Tools/mingw1120_64/bin/gcc.exe")
# set(CMAKE_CXX_COMPILER "C:/Qt/Tools/mingw1120_64/bin/g++.exe")


#==========================Inclusion of Qt=====================#
set(CMAKE_INCLUDE_CURRENT_DIR ON)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTOUIC ON)

# Set Qt installation path if needed
set(CMAKE_PREFIX_PATH $ENV{QTDIR})

# Find required Qt5 packages
find_package(Qt5Core REQUIRED)
find_package(Qt5Gui REQUIRED)
find_package(Qt5OpenGL REQUIRED)
find_package(Qt5Xml REQUIRED)
find_package(Qt5Widgets REQUIRED)

#==========================Inclusion of VTK=====================#
set(VTK_DIR $ENV{VTK_DIR})
find_package(VTK REQUIRED)

#==========================Inclusion of OpenCASCADE=====================#
set(CMAKE_NO_SYSTEM_FROM_IMPORTED ON)
set(OpenCASCADE_DIR "$ENV{CASROOT}/cmake")
find_package(OpenCASCADE REQUIRED PATHS "${OpenCASCADE_DIR}" NO_DEFAULT_PATH)


set(SOURCE_DIR "${CMAKE_SOURCE_DIR}/src")
set(CMAKE_AUTOUIC_SEARCH_PATHS ${CMAKE_AUTOUIC_SEARCH_PATHS} ${SOURCE_DIR})

qt5_add_resources(PROJECT_RESOURCES "${CMAKE_SOURCE_DIR}/Resource/Resource.qrc")

include_directories(${SOURCE_DIR})

# Include OpenCASCADE headers
set(OPENCASCADE_INC "D:/OCCT-Install/inc")
include_directories("${OPENCASCADE_INC}")

# Gather all source files (headers, source, and UI files)
file(GLOB_RECURSE SOURCES
    "${SOURCE_DIR}/*.ui"
    "${SOURCE_DIR}/*.h"
    "${SOURCE_DIR}/*.cpp"
)

#==========================Add forms directory to the AUTOUIC search paths=====================#


#==========================Add the executable=====================#
if (WIN32)
    # For Windows, create an executable with resources
    add_executable(CadAI WIN32 ${SOURCES} ${PROJECT_RESOURCES})
elseif (UNIX)
    # For UNIX systems (Linux/macOS), create the executable
    add_executable(CadAI ${SOURCES})
endif()

#==========================Linking Libraries=====================#
# Link with Qt libraries
target_link_libraries(CadAI Qt5::OpenGL)
target_link_libraries(CadAI Qt5::Xml)
target_link_libraries(CadAI Qt5::Widgets)

# Link with VTK libraries
# target_link_libraries(CadAI ${VTK_LIBRARIES})

# Link with OpenCASCADE libraries
target_link_libraries(CadAI ${OpenCASCADE_LIBRARIES})

# Optional: Link with other libraries as needed
# target_link_libraries(CadAI ${QT_LIBRARIES} ${OPENGL_LIBRARIES})
