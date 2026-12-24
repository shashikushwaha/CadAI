#ifndef DIALOGPOINT_H
#define DIALOGPOINT_H

#include <QDialog>

namespace Ui {
class DialogPoint;
}

class DialogPoint : public QDialog
{
    Q_OBJECT

public:
    explicit DialogPoint(QWidget *parent = nullptr);
    ~DialogPoint();
    std::vector<double> GetOrigin() const;

private slots:
    void on_buttonBox_accepted();

private:
    Ui::DialogPoint *ui;
};

#endif // DIALOGPOINT_H
