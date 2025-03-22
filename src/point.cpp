#include "point.h"
#include <gp_Lin.hxx>
#include <gp_Pnt.hxx>
#include <gp_Dir.hxx>
#include <gp_Vec.hxx>
#include <BRepBuilderAPI_MakeVertex.hxx>
#include <Prs3d_PointAspect.hxx>
#include <Quantity_Color.hxx>
#include <AIS_Shape.hxx>
#include <TopoDS.hxx>
#include <TopoDS_Vertex.hxx>
#include <memory>
#include <VTKWidget.h>

Point::Point(std::shared_ptr<VTKWidget> vtkWidget1) {

    this->vtkWidget = vtkWidget1;
}

Point::~Point()
{

}

void Point::CreatePoint(const double x, const double y, const double z)
{
    gp_Pnt point(x,y,z);
    TopoDS_Vertex pointShape = BRepBuilderAPI_MakeVertex(point);
    std::vector<TopoDS_Shape> shapes;
    shapes.push_back(pointShape);
    this->vtkWidget->AddShapeToRender(shapes, 5);
}
