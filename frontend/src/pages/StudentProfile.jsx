import { useEffect, useState } from "react";

import {
  Paper,
  Typography,
  Grid,
  Box,
  Avatar,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  Divider,
} from "@mui/material";

import SchoolOutlinedIcon from "@mui/icons-material/SchoolOutlined";
import AssignmentTurnedInOutlinedIcon from "@mui/icons-material/AssignmentTurnedInOutlined";
import DeleteOutlineIcon from "@mui/icons-material/DeleteOutlineOutlined";
import PersonOutlineIcon from "@mui/icons-material/PersonOutlineOutlined";
import EmailOutlinedIcon from "@mui/icons-material/EmailOutlined";
import BadgeOutlinedIcon from "@mui/icons-material/BadgeOutlined";
import CalendarMonthOutlinedIcon from "@mui/icons-material/CalendarMonthOutlined";
import WcOutlinedIcon from "@mui/icons-material/WcOutlined";
import BusinessOutlinedIcon from "@mui/icons-material/BusinessOutlined";
import GroupsOutlinedIcon from "@mui/icons-material/GroupsOutlined";
import IconButton from "@mui/material/IconButton";

function StudentProfile() {
  const [student, setStudent] = useState(null);
  const [arrearHistory, setArrearHistory] = useState([]);

  const [openSGPA, setOpenSGPA] = useState(false);
  const [openBacklogs, setOpenBacklogs] = useState(false);

  const [selectedSemester, setSelectedSemester] =
    useState(null);

  const registerNumber =
    localStorage.getItem("register_number");

  useEffect(() => {
    fetchStudent();
  }, []);

  // ==========================================================
  // LOAD STUDENT DATA
  // ==========================================================

  const fetchStudent = async () => {
    try {
      const response = await fetch("/api/students");

      const students = await response.json();

      const currentStudent = students.find(
        (s) =>
          s.register_number === registerNumber
      );

      if (!currentStudent) {
        return;
      }

      const response2 = await fetch(
        `/api/student/${currentStudent.id}`
      );

      const data = await response2.json();

      setStudent(data);

      const historyResponse = await fetch(
        `/api/student/${currentStudent.id}/arrear-history`
      );

      const historyData =
        await historyResponse.json();

      setArrearHistory(historyData);
    } catch (error) {
      console.log(error);
    }
  };

  // ==========================================================
  // DELETE SEMESTER
  // ==========================================================

  const handleDeleteSemester = async (id) => {
    const confirmDelete = window.confirm(
      "Are you sure you want to delete this semester?"
    );

    if (!confirmDelete) return;

    try {
      const response = await fetch(
        `/api/semester/${id}`,
        {
          method: "DELETE",
        }
      );

      if (!response.ok) {
        throw new Error(
          "Failed to delete semester"
        );
      }

      window.location.reload();
    } catch (error) {
      console.error(
        "Error deleting semester:",
        error
      );

      alert("Unable to delete semester.");
    }
  };

  // ==========================================================
  // LOADING
  // ==========================================================

  if (!student) {
    return (
      <Box
        sx={{
          minHeight: "100vh",
          backgroundColor: "#f6f8fc",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily:
            "'Inter', 'Segoe UI', Arial, sans-serif",
        }}
      >
        <Typography
          sx={{
            color: "#64748b",
            fontSize: "15px",
            fontWeight: 500,
          }}
        >
          Loading profile...
        </Typography>
      </Box>
    );
  }

  // ==========================================================
  // SEMESTER RESULTS
  // ==========================================================

  const semesterResults =
    student.semester_results || [];

  // ==========================================================
  // PERSONAL INFORMATION FIELD
  // ==========================================================

  const InformationField = ({
    icon,
    label,
    value,
    iconColor = "#315aa8",
    iconBackground = "#edf3ff",
  }) => (
    <Box
      sx={{
        display: "flex",
        alignItems: "center",
        gap: 1.4,

        py: 1.5,
        px: 0.8,

        minWidth: 0,

        borderBottom:
          "1px solid #edf1f6",

        transition: "all 0.2s ease",

        "&:hover": {
          borderBottomColor: "#cbd9ed",
        },
      }}
    >
      {/* ICON */}

      <Box
        sx={{
          width: 34,
          height: 34,

          borderRadius: "50%",

          backgroundColor:
            iconBackground,

          color: iconColor,

          display: "flex",
          alignItems: "center",
          justifyContent: "center",

          flexShrink: 0,
        }}
      >
        {icon}
      </Box>

      {/* INFORMATION */}

      <Box
        sx={{
          minWidth: 0,
          flex: 1,
        }}
      >
        <Typography
          sx={{
            fontSize: "11.5px",
            color: "#718096",
            fontWeight: 500,
            mb: 0.25,
            letterSpacing: "0.2px",
          }}
        >
          {label}
        </Typography>

        <Typography
          sx={{
            fontSize: "14px",
            color: "#1f3556",
            fontWeight: 650,
            lineHeight: 1.35,
            wordBreak: "break-word",
          }}
        >
          {value || "-"}
        </Typography>
      </Box>
    </Box>
  );

  // ==========================================================
  // RETURN
  // ==========================================================

  return (
    <Box
      sx={{
        minHeight: "100vh",

        backgroundColor: "#f6f8fc",

        px: {
          xs: 2,
          sm: 3,
          md: 4,
        },

        py: {
          xs: 2.5,
          md: 3.5,
        },

        fontFamily:
          "'Inter', 'Segoe UI', Arial, sans-serif",

        color: "#263449",
      }}
    >

      {/* ======================================================
          PROFILE HEADER
      ====================================================== */}

      <Paper
        elevation={0}
        sx={{
          p: {
            xs: 2.5,
            sm: 3,
            md: 3.5,
          },

          borderRadius: 3,

          background:
            "linear-gradient(135deg, #173b7a 0%, #2d63b3 100%)",

          color: "#ffffff",

          mb: 3,

          border:
            "1px solid rgba(255,255,255,0.08)",

          boxShadow:
            "0 8px 24px rgba(30,58,138,0.16)",
        }}
      >
        <Box
          sx={{
            display: "flex",
            alignItems: "center",

            gap: {
              xs: 2,
              sm: 2.5,
            },

            flexDirection: {
              xs: "column",
              sm: "row",
            },

            textAlign: {
              xs: "center",
              sm: "left",
            },
          }}
        >

          {/* AVATAR */}

          <Avatar
            sx={{
              width: {
                xs: 78,
                sm: 88,
              },

              height: {
                xs: 78,
                sm: 88,
              },

              bgcolor: "#ffffff",

              color: "#214a8c",

              fontSize: {
                xs: 32,
                sm: 36,
              },

              fontWeight: 700,

              border:
                "4px solid rgba(255,255,255,0.18)",

              boxShadow:
                "0 4px 14px rgba(0,0,0,0.12)",
            }}
          >
            {student.student_name?.charAt(0)}
          </Avatar>

          {/* NAME + CGPA */}

          <Box
            sx={{
              flex: 1,
            }}
          >
            <Typography
              sx={{
                fontFamily:
                  "'Times New Roman', Times, serif",

                fontSize: {
                  xs: "25px",
                  sm: "29px",
                  md: "31px",
                },

                fontWeight: 700,

                letterSpacing: "0px",

                lineHeight: 1.25,

                mb: 0.8,
              }}
            >
              {student.student_name}
            </Typography>

            <Typography
              sx={{
                fontFamily:
                  "'Times New Roman', Times, serif",

                fontSize: {
                  xs: "16px",
                  sm: "18px",
                },

                color: "#dbeafe",

                fontWeight: 600,

                letterSpacing: "0.3px",
              }}
            >
              CGPA :{" "}
              <Box
                component="span"
                sx={{
                  color: "#ffffff",
                  fontWeight: 700,
                }}
              >
                {Number(
                  student.current_cgpa
                ).toFixed(3)}
              </Box>
            </Typography>
          </Box>
        </Box>
      </Paper>

      {/* ======================================================
          PERSONAL INFORMATION
      ====================================================== */}

      <Paper
        elevation={0}
        sx={{
          p: {
            xs: 2.2,
            sm: 3,
            md: 3.5,
          },

          borderRadius: 3,

          backgroundColor: "#ffffff",

          border:
            "1px solid #e5eaf1",

          boxShadow:
            "0 3px 12px rgba(15,23,42,0.05)",

          mb: 3,
        }}
      >

        {/* HEADER */}

        <Box
          sx={{
            display: "flex",
            alignItems: "center",
            gap: 1.3,
            mb: 2.5,
          }}
        >
          <Box
            sx={{
              width: 40,
              height: 40,

              borderRadius: 2,

              backgroundColor: "#eaf1ff",

              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <PersonOutlineIcon
              sx={{
                color: "#285bb5",
                fontSize: 23,
              }}
            />
          </Box>

          <Box>
            <Typography
              sx={{
                fontSize: {
                  xs: "19px",
                  md: "21px",
                },

                fontWeight: 700,

                color: "#1e467f",

                lineHeight: 1.3,
              }}
            >
              Personal Information
            </Typography>

            <Typography
              sx={{
                fontSize: "12px",
                color: "#7b8ba3",
                mt: 0.2,
              }}
            >
              Student profile details
            </Typography>
          </Box>
        </Box>

        <Divider
          sx={{
            mb: 2,
            borderColor: "#e5eaf1",
          }}
        />

        {/* INFORMATION GRID */}

        <Grid
          container
          columnSpacing={{
            xs: 1.5,
            sm: 3,
            md: 4,
          }}
          rowSpacing={0}
        >

          <Grid item xs={12} sm={6}>
            <InformationField
              icon={
                <PersonOutlineIcon
                  sx={{ fontSize: 18 }}
                />
              }
              label="Name"
              value={student.student_name}
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <InformationField
              icon={
                <BadgeOutlinedIcon
                  sx={{ fontSize: 18 }}
                />
              }
              label="Register Number"
              value={
                student.register_number
              }
              iconColor="#6a4db5"
              iconBackground="#f1edff"
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <InformationField
              icon={
                <CalendarMonthOutlinedIcon
                  sx={{ fontSize: 18 }}
                />
              }
              label="Batch"
              value={student.batch}
              iconColor="#b26b22"
              iconBackground="#fff4e8"
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <InformationField
              icon={
                <WcOutlinedIcon
                  sx={{ fontSize: 18 }}
                />
              }
              label="Gender"
              value={student.gender}
              iconColor="#a44f79"
              iconBackground="#fff0f6"
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <InformationField
              icon={
                <EmailOutlinedIcon
                  sx={{ fontSize: 18 }}
                />
              }
              label="Email"
              value={student.email}
              iconColor="#247a72"
              iconBackground="#eaf8f6"
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <InformationField
              icon={
                <BusinessOutlinedIcon
                  sx={{ fontSize: 18 }}
                />
              }
              label="Department"
              value={
                student.department || "CSBS"
              }
              iconColor="#315aa8"
              iconBackground="#edf3ff"
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <InformationField
              icon={
                <GroupsOutlinedIcon
                  sx={{ fontSize: 18 }}
                />
              }
              label="Section"
              value={
                student.section || "A"
              }
              iconColor="#805c2e"
              iconBackground="#fff5e8"
            />
          </Grid>

        </Grid>
      </Paper>

      {/* ======================================================
          ACADEMIC INFORMATION
      ====================================================== */}

      <Paper
        elevation={0}
        sx={{
          p: {
            xs: 2.2,
            sm: 3,
            md: 3.5,
          },

          borderRadius: 3,

          backgroundColor: "#ffffff",

          border:
            "1px solid #e5eaf1",

          boxShadow:
            "0 3px 12px rgba(15,23,42,0.05)",
        }}
      >

        {/* HEADER */}

        <Box
          sx={{
            display: "flex",
            alignItems: "center",
            gap: 1.3,
            mb: 2.5,
          }}
        >
          <Box
            sx={{
              width: 40,
              height: 40,

              borderRadius: 2,

              backgroundColor: "#eaf1ff",

              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <SchoolOutlinedIcon
              sx={{
                color: "#285bb5",
                fontSize: 23,
              }}
            />
          </Box>

          <Box>
            <Typography
              sx={{
                fontSize: {
                  xs: "19px",
                  md: "21px",
                },

                fontWeight: 700,

                color: "#1e467f",

                lineHeight: 1.3,
              }}
            >
              Academic Information
            </Typography>

            <Typography
              sx={{
                fontSize: "12px",
                color: "#7b8ba3",
                mt: 0.2,
              }}
            >
              Semester-wise academic performance
            </Typography>
          </Box>
        </Box>

        <Divider
          sx={{
            mb: 2.5,
            borderColor: "#e5eaf1",
          }}
        />

        {/* ==================================================
            SEMESTERS
        ================================================== */}

        {[1, 2, 3, 4, 5, 6, 7, 8].map(
          (semester) => {

            const result =
              semesterResults.find(
                (sem) =>
                  sem.semester === semester
              );

            const backlogCount =
              result
                ? (result.subjects || []).filter(
                    (sub) => {
                      const grade =
                        sub.grade
                          ?.trim()
                          .toUpperCase();

                      return (
                        grade === "RA" ||
                        grade === "U" ||
                        grade === "F" ||
                        grade === "FAIL"
                      );
                    }
                  ).length
                : 0;

            return (
              <Box
                key={semester}
                sx={{
                  mb:
                    semester === 8
                      ? 0
                      : 1.4,

                  p: {
                    xs: 1.7,
                    sm: 2,
                  },

                  borderRadius: 2.5,

                  border:
                    "1px solid #dfe6ef",

                  backgroundColor:
                    result
                      ? "#ffffff"
                      : "#fafbfd",

                  display: "flex",

                  justifyContent:
                    "space-between",

                  alignItems:
                    "center",

                  gap: 2,

                  flexWrap: "wrap",

                  transition:
                    "all 0.2s ease",

                  "&:hover": {
                    borderColor:
                      result
                        ? "#b8ccec"
                        : "#dfe6ef",

                    backgroundColor:
                      result
                        ? "#fbfdff"
                        : "#fafbfd",

                    boxShadow:
                      result
                        ? "0 4px 12px rgba(30,58,138,0.07)"
                        : "none",
                  },
                }}
              >

                {/* SEMESTER INFO */}

                <Box
                  sx={{
                    display: "flex",
                    alignItems: "center",
                    gap: 1.5,
                    minWidth: 180,
                  }}
                >
                  <Box
                    sx={{
                      width: 40,
                      height: 40,

                      borderRadius: 2,

                      backgroundColor:
                        result
                          ? "#eaf1ff"
                          : "#f1f4f8",

                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",

                      flexShrink: 0,
                    }}
                  >
                    <AssignmentTurnedInOutlinedIcon
                      sx={{
                        color:
                          result
                            ? "#2860bd"
                            : "#9aa5b5",

                        fontSize: 21,
                      }}
                    />
                  </Box>

                  <Box>
                    <Typography
                      sx={{
                        fontSize:
                          "14.5px",

                        fontWeight: 650,

                        color:
                          "#203958",

                        lineHeight: 1.3,
                      }}
                    >
                      Semester{" "}
                      {semester}
                    </Typography>

                    {result ? (
                      <Typography
                        sx={{
                          fontSize:
                            "11.5px",

                          color:
                            "#198754",

                          fontWeight:
                            700,

                          mt: 0.3,
                        }}
                      >
                        Completed
                      </Typography>
                    ) : (
                      <Typography
                        sx={{
                          fontSize:
                            "11.5px",

                          color:
                            "#9aa5b5",

                          fontWeight:
                            500,

                          mt: 0.3,
                        }}
                      >
                        Not uploaded
                      </Typography>
                    )}
                  </Box>
                </Box>

                {/* ACTIONS */}

                {result ? (
                  <Box
                    sx={{
                      display: "flex",
                      gap: 0.8,
                      alignItems:
                        "center",
                      flexWrap:
                        "wrap",
                      marginLeft:
                        "auto",
                    }}
                  >

                    {/* SGPA */}

                    <Button
                      onClick={() => {
                        setSelectedSemester(
                          result
                        );

                        setOpenSGPA(true);
                      }}
                      sx={{
                        borderRadius: 2,

                        textTransform:
                          "none",

                        fontWeight: 700,

                        backgroundColor:
                          "#e8f0ff",

                        color:
                          "#2459a8",

                        border:
                          "1px solid #cddcff",

                        px: {
                          xs: 1.4,
                          sm: 1.8,
                        },

                        py: 0.8,

                        minWidth: {
                          xs: 100,
                          sm: 115,
                        },

                        fontSize: {
                          xs: "12px",
                          sm: "13px",
                        },

                        boxShadow:
                          "none",

                        "&:hover": {
                          backgroundColor:
                            "#dbe7ff",

                          borderColor:
                            "#b9ccf5",

                          boxShadow:
                            "0 2px 7px rgba(37,88,168,0.12)",
                        },
                      }}
                    >
                      SGPA{" "}
                      <Box
                        component="span"
                        sx={{
                          ml: 0.5,
                          fontWeight:
                            800,
                        }}
                      >
                        {Number(
                          result.sgpa
                        ).toFixed(3)}
                      </Box>
                    </Button>

                    {/* BACKLOGS */}

                    <Button
                      onClick={() => {
                        setSelectedSemester(
                          result
                        );

                        setOpenBacklogs(
                          true
                        );
                      }}
                      sx={{
                        borderRadius: 2,

                        textTransform:
                          "none",

                        fontWeight: 700,

                        backgroundColor:
                          backlogCount > 0
                            ? "#fff0f0"
                            : "#e9f7ef",

                        color:
                          backlogCount > 0
                            ? "#c62828"
                            : "#198754",

                        border:
                          backlogCount > 0
                            ? "1px solid #f2caca"
                            : "1px solid #c9ead6",

                        px: {
                          xs: 1.4,
                          sm: 1.8,
                        },

                        py: 0.8,

                        minWidth: {
                          xs: 100,
                          sm: 115,
                        },

                        fontSize: {
                          xs: "12px",
                          sm: "13px",
                        },

                        boxShadow:
                          "none",

                        "&:hover": {
                          backgroundColor:
                            backlogCount > 0
                              ? "#ffe2e2"
                              : "#dff3e7",

                          borderColor:
                            backlogCount > 0
                              ? "#eab5b5"
                              : "#b7dfc7",

                          boxShadow:
                            "0 2px 7px rgba(0,0,0,0.06)",
                        },
                      }}
                    >
                      Backlogs{" "}
                      <Box
                        component="span"
                        sx={{
                          ml: 0.5,
                          fontWeight:
                            800,
                        }}
                      >
                        {backlogCount}
                      </Box>
                    </Button>

                    {/* DELETE */}

                    <IconButton
                      onClick={() =>
                        handleDeleteSemester(
                          result.id
                        )
                      }
                      sx={{
                        width: 38,
                        height: 38,

                        ml: 0.4,

                        color:
                          "#d14343",

                        backgroundColor:
                          "#fff1f1",

                        border:
                          "1px solid #f2d0d0",

                        "&:hover": {
                          color:
                            "#b91c1c",

                          backgroundColor:
                            "#ffe1e1",

                          borderColor:
                            "#e9b5b5",

                          transform:
                            "scale(1.04)",
                        },

                        transition:
                          "all 0.2s ease",
                      }}
                    >
                      <DeleteOutlineIcon
                        sx={{
                          fontSize: 20,
                        }}
                      />
                    </IconButton>
                  </Box>
                ) : (
                  <Typography
                    sx={{
                      color:
                        "#a1aab7",

                      fontWeight: 500,

                      fontSize: "12px",

                      marginLeft:
                        "auto",

                      mr: 1,
                    }}
                  >
                    Not Uploaded
                  </Typography>
                )}
              </Box>
            );
          }
        )}
      </Paper>

      {/* ======================================================
          SGPA DETAILS DIALOG
      ====================================================== */}

      <Dialog
        open={openSGPA}
        onClose={() =>
          setOpenSGPA(false)
        }
        fullWidth
        maxWidth="md"
        PaperProps={{
          sx: {
            borderRadius: 3,
          },
        }}
      >
        <DialogTitle
          sx={{
            fontWeight: 700,
            color: "#263b63",
            fontSize: "20px",
          }}
        >
          Semester{" "}
          {selectedSemester?.semester}{" "}
          Grade Details
        </DialogTitle>

        <DialogContent>
          <Table>
            <TableHead
              sx={{
                "& .MuiTableCell-head": {
                  backgroundColor:
                    "#315aa8",
                  color: "#fff",
                  fontWeight: 600,
                },
              }}
            >
              <TableRow>
                <TableCell>
                  Subject Code
                </TableCell>

                <TableCell>
                  Subject Name
                </TableCell>

                <TableCell>
                  Grade
                </TableCell>
              </TableRow>
            </TableHead>

            <TableBody>
              {selectedSemester?.subjects?.map(
                (sub, index) => (
                  <TableRow key={index}>
                    <TableCell>
                      {sub.subject_code}
                    </TableCell>

                    <TableCell>
                      {sub.subject_name}
                    </TableCell>

                    <TableCell
                      sx={{
                        fontWeight: 700,
                        color: "#315aa8",
                      }}
                    >
                      {sub.grade}
                    </TableCell>
                  </TableRow>
                )
              )}
            </TableBody>
          </Table>
        </DialogContent>

        <DialogActions
          sx={{
            p: 2,
          }}
        >
          <Button
            onClick={() =>
              setOpenSGPA(false)
            }
            sx={{
              textTransform: "none",
              fontWeight: 600,
              color: "#315aa8",
            }}
          >
            Close
          </Button>
        </DialogActions>
      </Dialog>

      {/* ======================================================
          BACKLOG DETAILS DIALOG
      ====================================================== */}

      <Dialog
        open={openBacklogs}
        onClose={() =>
          setOpenBacklogs(false)
        }
        fullWidth
        maxWidth="md"
        PaperProps={{
          sx: {
            borderRadius: 3,
          },
        }}
      >
        <DialogTitle
          sx={{
            fontWeight: 700,
            color: "#263b63",
            fontSize: "20px",
          }}
        >
          Semester{" "}
          {selectedSemester?.semester}{" "}
          Backlog Details
        </DialogTitle>

        <DialogContent
          sx={{
            mt: 1,
          }}
        >
          <Table>
            <TableHead
              sx={{
                "& .MuiTableCell-head": {
                  backgroundColor:
                    "#315aa8",

                  color: "#fff",

                  fontWeight: 600,
                },
              }}
            >
              <TableRow>
                <TableCell>
                  Subject Code
                </TableCell>

                <TableCell>
                  Subject Name
                </TableCell>

                <TableCell>
                  Status
                </TableCell>
              </TableRow>
            </TableHead>

            <TableBody>

              {/* CURRENT BACKLOGS */}

              {selectedSemester?.subjects
                ?.filter((sub) => {
                  const grade =
                    sub.grade
                      ?.trim()
                      .toUpperCase();

                  return (
                    grade === "RA" ||
                    grade === "U" ||
                    grade === "F" ||
                    grade === "FAIL"
                  );
                })
                .length > 0 ? (

                selectedSemester?.subjects
                  ?.filter((sub) => {
                    const grade =
                      sub.grade
                        ?.trim()
                        .toUpperCase();

                    return (
                      grade === "RA" ||
                      grade === "U" ||
                      grade === "F" ||
                      grade === "FAIL"
                    );
                  })
                  .map((sub) => (
                    <TableRow
                      key={
                        sub.subject_code
                      }
                    >
                      <TableCell>
                        {sub.subject_code}
                      </TableCell>

                      <TableCell>
                        {sub.subject_name}
                      </TableCell>

                      <TableCell
                        sx={{
                          color:
                            "#c62828",
                          fontWeight: 700,
                        }}
                      >
                        {sub.grade}
                      </TableCell>
                    </TableRow>
                  ))

              ) : (
                <TableRow>
                  <TableCell
                    colSpan={3}
                    align="center"
                    sx={{
                      color: "#198754",
                      fontWeight: 600,
                      fontSize: "15px",
                      py: 3,
                    }}
                  >
                    🎉 No Current
                    Backlogs
                  </TableCell>
                </TableRow>
              )}

              {/* CLEARED ARREAR HISTORY */}

              {arrearHistory
                ?.filter(
                  (item) =>
                    Number(
                      item.semester
                    ) ===
                    Number(
                      selectedSemester?.semester
                    )
                )
                .length > 0 && (
                <>
                  <TableRow>
                    <TableCell
                      colSpan={3}
                      sx={{
                        bgcolor:
                          "#eaf7ef",

                        color:
                          "#287346",

                        fontWeight:
                          700,

                        textAlign:
                          "center",

                        fontSize:
                          "14px",
                      }}
                    >
                      Previously Cleared
                      Arrears
                    </TableCell>
                  </TableRow>

                  {arrearHistory
                    .filter(
                      (item) =>
                        Number(
                          item.semester
                        ) ===
                        Number(
                          selectedSemester?.semester
                        )
                    )
                    .map((item) => (
                      <TableRow
                        key={item.id}
                      >
                        <TableCell>
                          {
                            item.subject_code
                          }
                        </TableCell>

                        <TableCell>
                          {
                            item.subject_name
                          }
                        </TableCell>

                        <TableCell
                          sx={{
                            color:
                              "#198754",

                            fontWeight:
                              700,
                          }}
                        >
                          {
                            item.old_grade
                          }{" "}
                          →{" "}
                          {
                            item.new_grade
                          }
                        </TableCell>
                      </TableRow>
                    ))}

                  {/* ARREAR GPA */}

                  <TableRow>
                    <TableCell
                      colSpan={2}
                      align="right"
                      sx={{
                        fontWeight: 700,
                        color: "#315aa8",
                      }}
                    >
                      Arrear GPA
                    </TableCell>

                    <TableCell
                      sx={{
                        color: "#315aa8",
                        fontWeight: 700,
                      }}
                    >
                      {Number(
                        arrearHistory.find(
                          (item) =>
                            Number(
                              item.semester
                            ) ===
                            Number(
                              selectedSemester?.semester
                            )
                        )?.arrear_gpa || 0
                      ).toFixed(3)}
                    </TableCell>
                  </TableRow>
                </>
              )}
            </TableBody>
          </Table>
        </DialogContent>

        <DialogActions
          sx={{
            p: 2,
          }}
        >
          <Button
            onClick={() =>
              setOpenBacklogs(false)
            }
            sx={{
              textTransform: "none",
              fontWeight: 600,
              color: "#315aa8",
            }}
          >
            Close
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default StudentProfile;