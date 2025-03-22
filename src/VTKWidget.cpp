#include "VTKWidget.h"
#include <vtkRenderWindow.h>
#include <vtkProperty.h>
#include <vtkInteractorStyleTrackballCamera.h>

#include <QMouseEvent>
#include <vtkCellPicker.h>
#include <vtkGenericOpenGLRenderWindow.h>
#include <vtkRenderer.h>
#include <QVTKInteractor.h>
#include <vtkInteractorStyle.h>
#include <vtkSphereSource.h>
#include <vtkActor.h>
#include <vtkCamera.h>
#include <vtkProperty.h>
#include <vtkPolyDataMapper.h>
#include <vtkNamedColors.h>
#include <vtkInteractorStyleTrackballCamera.h>
#include <vtkExtractEdges.h>
#include <vtkEdgePoints.h>
#include <vtkCellCenters.h>
#include <vtkGlyph3D.h>
#include <vtkGenericRenderWindowInteractor.h>
#include <BRepBuilderAPI_MakeShape.hxx>
#include <BRepPrimAPI_MakeBox.hxx>
#include <TopoDS_Shape.hxx>
#include <TopExp_Explorer.hxx>
#include <BRepMesh_IncrementalMesh.hxx>
#include <Poly_Triangulation.hxx>
#include <TopoDS_Face.hxx>
#include <TopoDS.hxx>
#include <gp_Pln.hxx>
#include <Geom_Plane.hxx>
#include <IVtkOCC_Shape.hxx>
#include <IVtk_IShapeMesher.hxx>
#include <IVtk_IShapeData.hxx>
#include <IVtkOCC_ShapeMesher.hxx>
#include <IVtkTools_ShapeDataSource.hxx>
#include <IVtkTools_SubPolyDataFilter.hxx>
#include <BRepFilletAPI_MakeFillet.hxx>
#include <BRepAlgoAPI_Fuse.hxx>
#include <STEPControl_Writer.hxx>
#include <vtkCellPicker.h>
#include <QVTKOpenGLNativeWidget.h>
#include <vtkRendererCollection.h>
#include <STEPControl_Reader.hxx>
#include <TCollection_AsciiString.hxx>
#include <BRepTools.hxx>
#include <Geom_Line.hxx>
#include <BRepBuilderAPI_MakeEdge.hxx>
#include <gp_Lin.hxx>
#include <gp_Pnt.hxx>
#include <gp_Dir.hxx>
#include <gp_Vec.hxx>

//VTKWidget::VTKWidget(QWidget* parent)
//    : QVTKOpenGLNativeWidget(parent),
//    mRenderer(vtkSmartPointer<vtkRenderer>::New()),
//    mRenderWindow(vtkSmartPointer<vtkGenericOpenGLRenderWindow>::New()),
//    picker(vtkSmartPointer<vtkCellPicker>::New())
//{
//    vtkSmartPointer<vtkInteractorStyleTrackballCamera> interactorStyle = vtkSmartPointer<vtkInteractorStyleTrackballCamera>::New();
//    mInteractor = vtkSmartPointer<QVTKInteractor>::New();
//    mRenderWindow->AddRenderer(mRenderer);
//    mInteractor->SetRenderWindow(mRenderWindow);
//    //this->setRenderWindow(mRenderWindow);
//    //mRenderWindow->SetInteractor(mInteractor);
//    //mInteractor = mRenderWindow->GetInteractor();
//    mInteractor->SetInteractorStyle(interactorStyle);    
//    picker->SetTolerance(0.001);
//    mInteractor->Initialize();
//    mInteractor->SetPicker(picker);
//    mRenderer->SetBackground(0.26, 0.51, 1.02);
//
//
//}

VTKWidget::VTKWidget(vtkSmartPointer<vtkRenderWindow>& mRenderWindow, vtkSmartPointer<vtkRenderer>& mRenderer) {

    this->mRenderWindow = mRenderWindow;
    this->mRenderer = mRenderer;

}
VTKWidget::~VTKWidget(){}

    // mRenderWindow = this->renderWindow();
    // mRenderWindow->AddRenderer(mRenderer);
    // mInteractor = mRenderWindow->GetInteractor();
    // mInteractor->Initialize();
    // picker->SetTolerance(0.001);
    // mRenderer->SetBackground(0.26, 0.51, 1.02);
    // // mRenderer->GetActiveCamera()->Zoom(1.5);
    // mRenderer->ResetCamera();
    // mRenderWindow->Render();
    


//void CollectShapes(const TopoDS_Shape& shape) {
//    std::cout << "Collecting shapes from BREP file..." << std::endl;
//
//    // Explore Solids
//    for (TopExp_Explorer exp(shape, TopAbs_SOLID); exp.More(); exp.Next()) {
//        TopoDS_Solid solid = TopoDS::Solid(exp.Current());
//        std::cout << "Found a Solid." << std::endl;
//    }
//
//    // Explore Shells
//    for (TopExp_Explorer exp(shape, TopAbs_SHELL); exp.More(); exp.Next()) {
//        TopoDS_Shell shell = TopoDS::Shell(exp.Current());
//        std::cout << "Found a Shell." << std::endl;
//    }
//
//    // Explore Faces
//    for (TopExp_Explorer exp(shape, TopAbs_FACE); exp.More(); exp.Next()) {
//        TopoDS_Face face = TopoDS::Face(exp.Current());
//        std::cout << "Found a Face." << std::endl;
//    }
//
//    // Explore Wires
//    for (TopExp_Explorer exp(shape, TopAbs_WIRE); exp.More(); exp.Next()) {
//        TopoDS_Wire wire = TopoDS::Wire(exp.Current());
//        std::cout << "Found a Wire." << std::endl;
//    }
//
//    // Explore Edges
//    for (TopExp_Explorer exp(shape, TopAbs_EDGE); exp.More(); exp.Next()) {
//        TopoDS_Edge edge = TopoDS::Edge(exp.Current());
//        std::cout << "Found an Edge." << std::endl;
//    }
//
//    // Explore Vertices
//    for (TopExp_Explorer exp(shape, TopAbs_VERTEX); exp.More(); exp.Next()) {
//        TopoDS_Vertex vertex = TopoDS::Vertex(exp.Current());
//        std::cout << "Found a Vertex." << std::endl;
//    }
//}


// void VTKWidget::mousePressEvent(QMouseEvent *event)
// {
//     if (event->button() == Qt::RightButton) // Right-click event
//     {
//         int x = event->pos().x();
//         int y = this->height() - event->pos().y(); // Convert Qt coords to VTK

//         picker->Pick(x, y, 0, mRenderer);

//         vtkActor *pickedActor = picker->GetActor();
//         if (pickedActor)
//         {
//             pickedActor->GetProperty()->SetColor(1, 0, 0);
//             this->renderWindow()->Render();
//         }
//     }

//     QVTKOpenGLNativeWidget::mousePressEvent(event);
// }

void VTKWidget::OpenBrepFile(const std::string& filePath){
    BRep_Builder builder;
    std::ifstream file(filePath);
    if(!file){
        std::cerr<< "Error : cannot open BRep file : " << filePath << std::endl;
    }
    TopoDS_Shape shape;
    BRepTools::Read(shape, file, builder);
    std::vector<TopoDS_Shape> shapes;
    shapes.push_back(shape);
    AddShapeToRender(shapes);
}

// Retrieve all currently displayed shapes
std::vector<TopoDS_Shape> VTKWidget::GetDisplayedShapes() const {
    std::vector<TopoDS_Shape> shapes;

    vtkRendererCollection* renderers = this->mRenderWindow->GetRenderers();
    vtkRenderer* currentRenderer = renderers->GetFirstRenderer();

    if (currentRenderer) {
        vtkActorCollection* actors = currentRenderer->GetActors();
        actors->InitTraversal();

        vtkActor* actor;
        while ((actor = actors->GetNextActor())) {
            auto it = actorShapeMap.find(actor);
            if (it != actorShapeMap.end()) {
                shapes.push_back(it->second);
            }
        }
    }
    return shapes;
}

bool VTKWidget::ExportSTEPFile(const std::vector<TopoDS_Shape>& shapes, const std::string& filename) {
    STEPControl_Writer writer;
    for (const auto& shape : shapes) {
        writer.Transfer(shape, STEPControl_AsIs);
    }

    if (writer.Write(filename.c_str()) != IFSelect_RetDone) {
        std::cerr << "Failed to write STEP file: " << filename << std::endl;
        return false;
    }

    std::cout << "Successfully wrote STEP file: " << filename << std::endl;
    return true;
}

std::vector<TopoDS_Shape> VTKWidget::ImportSTEPFile(const std::string& filename) {
    std::vector<TopoDS_Shape> shapes;
    STEPControl_Reader reader;
    IFSelect_ReturnStatus status = reader.ReadFile(filename.c_str());


    if (status != IFSelect_RetDone) {
        std::cerr << "Failed to open STEP file: " << filename << std::endl;
    }
    reader.TransferRoots();
    for (Standard_Integer i = 1; i <= reader.NbRootsForTransfer(); ++i) {
        TopoDS_Shape shape = reader.OneShape(); // Get each shape
        if (!shape.IsNull()) {
            shapes.push_back(shape); // Add shape to the vector
        }
    }
    AddShapeToRender(shapes);
    std::cout << "Successfully open STEP file: " << filename << std::endl;
    return shapes;
}

//vtkSmartPointer<vtkActor> VTKWidget::CreateCube() {
//    TopoDS_Shape shape = BRepPrimAPI_MakeBox(gp_Pnt(0, 20, 100), 100, 100, 100);
//    BRepFilletAPI_MakeFillet fillet(shape);
//    for (TopExp_Explorer ex(shape, TopAbs_EDGE); ex.More(); ex.Next()) {
//        TopoDS_Edge Edge = TopoDS::Edge(ex.Current());
//        fillet.Add(5, Edge);
//    }
//    TopoDS_Shape blendedBox = fillet.Shape();
//
//    Handle(IVtkOCC_Shape) aShape = new IVtkOCC_Shape(blendedBox);
//    vtkSmartPointer<IVtkTools_ShapeDataSource> dataSource = vtkSmartPointer<IVtkTools_ShapeDataSource>::New();
//    dataSource->SetShape(aShape);
//    dataSource->Update();
//
//    //vtkSmartPointer<IVtkTools_ShapeDataSource> dataSource = vtkSmartPointer<IVtkTools_ShapeDataSource>::New();
//    //dataSource->SetShape(aShape);
//    //dataSource->Update();
//    vtkSmartPointer<vtkPolyData>  polyData = dataSource->GetOutput();
//    vtkSmartPointer<vtkPolyDataMapper> mapper = vtkSmartPointer<vtkPolyDataMapper>::New();
//    mapper->SetInputData(polyData);
//
//    vtkSmartPointer<vtkActor> actor = vtkSmartPointer<vtkActor>::New();
//    actor->SetMapper(mapper);
//    actorShapeMap[actor.GetPointer()] = shape;
//    return actor;
//
//}

vtkSmartPointer<vtkActor> VTKWidget::CreateUnitFeature()
{
    gp_Pnt p1(150, 150, 75);
    TopoDS_Shape s1 = BRepPrimAPI_MakeBox(300, 200, 200);
    TopoDS_Shape s2 = BRepPrimAPI_MakeBox(p1, 100, 200, 70);
    TopoDS_Shape uniteShape = BRepAlgoAPI_Fuse(s1, s2);
    BRepFilletAPI_MakeFillet fillet(uniteShape);
    for (TopExp_Explorer ex(uniteShape, TopAbs_EDGE); ex.More(); ex.Next()) {
        TopoDS_Edge Edge = TopoDS::Edge(ex.Current());
        fillet.Add(5, Edge);
    }
    TopoDS_Shape blendedBox = fillet.Shape();

    Handle(IVtkOCC_Shape) aShape = new IVtkOCC_Shape(blendedBox);
    vtkSmartPointer<IVtkTools_ShapeDataSource> dataSource = vtkSmartPointer<IVtkTools_ShapeDataSource>::New();
    dataSource->SetShape(aShape);
    dataSource->Update();

    //vtkSmartPointer<IVtkTools_ShapeDataSource> dataSource = vtkSmartPointer<IVtkTools_ShapeDataSource>::New();
    //dataSource->SetShape(aShape);
    //dataSource->Update();
    vtkSmartPointer<vtkPolyData>  polyData = dataSource->GetOutput();
    vtkSmartPointer<vtkPolyDataMapper> mapper = vtkSmartPointer<vtkPolyDataMapper>::New();
    mapper->SetInputData(polyData);

    vtkSmartPointer<vtkActor> actor = vtkSmartPointer<vtkActor>::New();
    actor->SetMapper(mapper);
    VTKWidget::ExportToSTEP(blendedBox, "C:\\Shashi\\OCCA\\QtVtkOcctProject\\build1\\test.step");
    return actor;
}
void VTKWidget::ExportToSTEP(const TopoDS_Shape& shape, const std::string& filename) {
    STEPControl_Writer writer;
    writer.Transfer(shape, STEPControl_AsIs);
    IFSelect_ReturnStatus status = writer.Write(filename.c_str());
    if (status != IFSelect_RetDone) {
        std::cerr << "Failed to export STEP file." << std::endl;
    }
}

void VTKWidget::DrawSphere()
{
    vtkNew<vtkNamedColors> colors;

    // Set the background color.
    std::array<unsigned char, 4> bkg{ {26, 51, 102, 255} };
    colors->SetColor("BkgColor", bkg.data());


    // Create Cylinder
    vtkSmartPointer<vtkCylinderSource> cylinderSourve = vtkSmartPointer<vtkCylinderSource>::New();
    cylinderSourve->SetHeight(10);
    cylinderSourve->SetRadius(5);
    cylinderSourve->Update();
    cylinderSourve->SetResolution(8);

    vtkSmartPointer<vtkPolyDataMapper> sphereMapper = vtkSmartPointer<vtkPolyDataMapper>::New();
    sphereMapper->SetInputData(cylinderSourve->GetOutput());
    vtkSmartPointer<vtkActor> sphere = vtkSmartPointer<vtkActor>::New();
    sphere->SetMapper(sphereMapper);
    sphere->GetProperty()->SetColor(
        colors->GetColor4d("Tomato").GetData());

    // extract edges
    vtkSmartPointer<vtkExtractEdges> extractEdges = vtkSmartPointer<vtkExtractEdges>::New();
    extractEdges->SetInputConnection(cylinderSourve->GetOutputPort());
    extractEdges->Update();
    vtkSmartPointer<vtkPolyDataMapper> edgesMapper = vtkSmartPointer<vtkPolyDataMapper>::New();
    edgesMapper->SetInputData(extractEdges->GetOutput());
    vtkSmartPointer<vtkActor> edgeActor = vtkSmartPointer<vtkActor>::New();
    edgeActor->SetMapper(edgesMapper);
    edgeActor->GetProperty()->SetColor(0.0, 0.0, 0.0);
    edgeActor->GetProperty()->SetLineWidth(2.0);



    // To display the edge points of the cylinder, you can extract the points that form the edges and render them as small spheres or dots. 
    // To do this, you can use the vtkCellCenters filter to extract the points from the edges and then display them using vtkGlyph3D to represent
    // them as small spheres or points.
    vtkSmartPointer<vtkCellCenters> cellCentersSource = vtkSmartPointer<vtkCellCenters>::New();
    cellCentersSource->SetInputConnection(extractEdges->GetOutputPort());
    cellCentersSource->Update();

    vtkSmartPointer<vtkSphereSource> sphereSource = vtkSmartPointer<vtkSphereSource>::New();
    sphereSource->SetRadius(0.1);

    vtkSmartPointer<vtkGlyph3D> glyph3D = vtkSmartPointer<vtkGlyph3D>::New();
    glyph3D->SetInputConnection(cellCentersSource->GetOutputPort());
    glyph3D->SetSourceConnection(sphereSource->GetOutputPort());
    glyph3D->Update();
    vtkSmartPointer<vtkPolyDataMapper> pointMapper = vtkSmartPointer<vtkPolyDataMapper>::New();
    pointMapper->SetInputData(glyph3D->GetOutput());

    vtkSmartPointer<vtkActor> pointActor = vtkSmartPointer<vtkActor>::New();
    pointActor->SetMapper(pointMapper);
    //pointActor->GetProperty()->SetPointSize(3);
    pointActor->GetProperty()->SetColor(0.0, 0.0, 0.0);
    VTKWidget::GetPoints(cylinderSourve, extractEdges);
    // Add the sphere actor to the OpenGL
    mRenderer->AddActor(sphere);
    mRenderer->AddActor(edgeActor);
    mRenderer->AddActor(pointActor);
    vtkSmartPointer<vtkActor> occActor = VTKWidget::CreateUnitFeature();
    //vtkSmartPointer<vtkActor> occActor = CreateCube();
    mRenderer->AddActor(occActor);
    //mRenderer->AddActor(startEndPointActor);
    //mRenderer->SetBackground(colors->GetColor3d("BkgColor").GetData());
    //mRenderer->AddViewProp(sphere);
    mRenderer->ResetCamera();
    mRenderer->GetActiveCamera()->Zoom(1.5);
  
}

void VTKWidget::CreateLine() {
    gp_Pnt p1(0, 0, 0);
    gp_Pnt p2(10, 0, 0);
    Handle(Geom_Line) geomLine = new Geom_Line(p1, gp_Dir(1, 0, 0));
    TopoDS_Edge edge = BRepBuilderAPI_MakeEdge(geomLine, p1, p2);
    gp_Pnt origin(0.0, 0.0, 0.0);
    gp_Dir direction(0.0, 0.0, 1.0);
    gp_Pnt p3(0, 0, 10);
    gp_Lin line(origin, direction);
    TopoDS_Edge edge1 = BRepBuilderAPI_MakeEdge(line, p1, p3);

    gp_Vec vec(p2, p3);        // Vector from p1 to p2
    gp_Dir dir(vec);           // Convert vector to direction

    gp_Lin line1(p2, dir);
    TopoDS_Edge edge2 = BRepBuilderAPI_MakeEdge(line1, p2, p3);
    std::vector<TopoDS_Shape> shapes;
    shapes.push_back(edge);
    shapes.push_back(edge1);
    shapes.push_back(edge2);
    AddShapeToRender(shapes);
}



void VTKWidget::CreateBlock(std::vector<double>& origin , std::vector<double>& dimension )
{
    gp_Pnt p1(origin[0], origin[1],  origin[2]);
    TopoDS_Shape s1 = BRepPrimAPI_MakeBox(p1, dimension[0], dimension[1], dimension[2]);
    std::vector<TopoDS_Shape> shapes;
    shapes.push_back(s1);
    AddShapeToRender(shapes);
}

void VTKWidget::FitView(){
    mRenderer->ResetCamera();
    mRenderWindow->Render();
}

void VTKWidget::AddShapeToRender(std::vector<TopoDS_Shape>& shapes, float pointSize){

    for (TopoDS_Shape& shape : shapes) {
        Handle(IVtkOCC_Shape) aShape = new IVtkOCC_Shape(shape);
        vtkSmartPointer<IVtkTools_ShapeDataSource> dataSource = vtkSmartPointer<IVtkTools_ShapeDataSource>::New();
        dataSource->SetShape(aShape);
        dataSource->Update();
        vtkSmartPointer<vtkPolyData>  polyData = dataSource->GetOutput();
        vtkSmartPointer<vtkPolyDataMapper> mapper = vtkSmartPointer<vtkPolyDataMapper>::New();
        mapper->SetInputData(polyData);

        vtkSmartPointer<vtkActor> actor = vtkSmartPointer<vtkActor>::New();
        actor->SetMapper(mapper);
        if(pointSize != 0.0){
            actor->GetProperty()->SetPointSize(pointSize);
        }
        this->mRenderer->AddActor(actor);
        this->actorShapeMap[actor] = shape;
    }
    this->mRenderer->ResetCamera();
    this->mRenderWindow->Render();
    FitView();
    // mRenderer->GetActiveCamera()->Zoom(0.5);
}



void VTKWidget::GetPoints(vtkSmartPointer<vtkCylinderSource>& cylinderSourve, vtkSmartPointer<vtkExtractEdges>& extractEdges) {

    vtkSmartPointer<vtkPolyData> edgePolyData = extractEdges->GetOutput();
    vtkSmartPointer<vtkPoints> points = edgePolyData->GetPoints();
    vtkSmartPointer<vtkCellArray> lines = edgePolyData->GetLines();
    vtkIdType npts;
    const vtkIdType* pts;
    // Traverse through the lines
    lines->InitTraversal();
    std::vector<std::pair<vtkVector3d, vtkVector3d>> edgePoints;
    while (lines->GetNextCell(npts, pts))
    {
        if (npts == 2)
        {
            double p1[3], p2[3];
            points->GetPoint(pts[0], p1);
            points->GetPoint(pts[1], p2);
            edgePoints.emplace_back(vtkVector3d(p1), vtkVector3d(p2));
            std::cout << "Edge Start: (" << p1[0] << ", " << p1[1] << ", " << p1[2] << ") "
                << "End: (" << p2[0] << ", " << p2[1] << ", " << p2[2] << ")\n";
        }
    }
    vtkSmartPointer<vtkPoints> startEndPoints = vtkSmartPointer<vtkPoints>::New();

    for (const auto& edgePoint : edgePoints) {
        startEndPoints->InsertNextPoint(edgePoint.first.GetData());
        startEndPoints->InsertNextPoint(edgePoint.second.GetData());
    }

    vtkSmartPointer<vtkPolyData> pointsPolyData = vtkSmartPointer<vtkPolyData>::New();
    pointsPolyData->SetPoints(startEndPoints);
    vtkSmartPointer<vtkSphereSource> sphereSource = vtkSmartPointer<vtkSphereSource>::New();
    sphereSource->SetRadius(0.1);

    vtkSmartPointer<vtkGlyph3D> glyph = vtkSmartPointer<vtkGlyph3D>::New();
    glyph->SetInputData(pointsPolyData);
    glyph->SetSourceConnection(sphereSource->GetOutputPort());

    vtkSmartPointer<vtkPolyDataMapper> glyphMapper = vtkSmartPointer<vtkPolyDataMapper>::New();
    glyphMapper->SetInputConnection(glyph->GetOutputPort());

    vtkSmartPointer<vtkActor> glyphActor = vtkSmartPointer<vtkActor>::New();
    glyphActor->SetMapper(glyphMapper);
    glyphActor->GetProperty()->SetColor(1.0, 0.0, 0.0);
    mRenderer->AddActor(glyphActor);

    //return glyphActor;
}
