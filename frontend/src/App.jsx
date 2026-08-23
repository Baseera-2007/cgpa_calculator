import { Routes, Route } from "react-router-dom";

import Attendance from "./pages/Attendance";
import SubjectAttendance from "./pages/SubjectAttendance";

import MainLayout from "./layouts/MainLayout";

// Authentication
import Signin from "./pages/Signin";
import Signup from "./pages/Signup";
import ForgotPassword from "./pages/ForgotPassword";
import VerifyCode from "./pages/VerifyCode";
import ResetPassword from "./pages/ResetPassword";

// Staff Pages
import Home from "./pages/Home";
import Students from "./pages/Students";
import Reports from "./pages/Reports";
import Settings from "./pages/Settings";
import MySubjects from "./pages/MySubjects";

// Student Pages
import UploadResult from "./pages/UploadResult";
import StudentProfile from "./pages/StudentProfile";

function App() {
  return (
    <Routes>

      {/* Authentication */}
      <Route path="/" element={<Signin />} />
      <Route path="/signup" element={<Signup />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      <Route path="/verify-code" element={<VerifyCode />} />
      <Route path="/reset-password" element={<ResetPassword />} />

      {/* Staff Portal */}
      <Route path="/staff" element={<MainLayout />}>
        <Route index element={<Home />} />

        <Route
          path="students"
          element={<Students />}
        />

        <Route
          path="my-subjects"
          element={<MySubjects />}
        />

        <Route
          path="subject-attendance"
          element={<SubjectAttendance />}
        />

        <Route
          path="attendance"
          element={<Attendance />}
        />

        <Route
          path="reports"
          element={<Reports />}
        />

        <Route
          path="settings"
          element={<Settings />}
        />
      </Route>

      {/* Student Portal */}
      <Route path="/student" element={<MainLayout />}>
        <Route
          index
          element={<UploadResult />}
        />

        <Route
          path="profile"
          element={<StudentProfile />}
        />
      </Route>

    </Routes>
  );
}

export default App;