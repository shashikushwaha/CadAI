#ifndef POINT_H
#define POINT_H

#include <memory>
#include <vector>
#include <TopoDS_Shape.hxx>

class Point
{
public:
    //Point(std::shared_ptr<VTKWidget> vtkWidget);
    Point();
    ~Point();
    std::vector<TopoDS_Shape> CreatePoint(const double x, const double y, const double z);

private:
    //std::shared_ptr<VTKWidget> vtkWidget;
};

#endif // POINT_H
