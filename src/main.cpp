#include "cadai.h"

#include <QApplication>

int main(int argc, char *argv[])
{
    QApplication a(argc, argv);
    CadAI w;
    w.show();
    return a.exec();
}
