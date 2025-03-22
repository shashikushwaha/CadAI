#ifndef POINT_H
#define POINT_H

#include <memory>
#include <VTKWidget.h>


class Point
{
public:
    Point(std::shared_ptr<VTKWidget> vtkWidget);
    ~Point();
    void CreatePoint(const double x, const double y, const double z);

private:
    std::shared_ptr<VTKWidget> vtkWidget;
};

#endif // POINT_H
