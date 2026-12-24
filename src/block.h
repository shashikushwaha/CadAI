#ifndef BLOCK_H
#define BLOCK_H

#include <QDialog>
#include <vector>

namespace Ui {
class Block;
}

class Block : public QDialog
{
    Q_OBJECT

public:
    explicit Block(QWidget *parent = nullptr);
    ~Block();
    std::vector<double> GetOrigin() const;
    std::vector<double> GetBlockDimensions() const;

private slots:
    void on_buttonBox_accepted();

private:
    Ui::Block *ui;
};

#endif // BLOCK_H
