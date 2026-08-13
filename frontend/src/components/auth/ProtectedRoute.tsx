import React from 'react';
import { useAuth, type Role } from '../../context/AuthContext';
import { useNavigate } from '../../lib/router';
import { Loader2 } from 'lucide-react';

interface ProtectedRouteProps {
  children: React.ReactNode;
  allowedRoles?: Role[];
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children, allowedRoles }) => {
  const { user, isAuthenticated, isLoading } = useAuth();
  const navigate = useNavigate();

  React.useEffect(() => {
    if (!isLoading) {
      if (!isAuthenticated) {
        navigate('/login');
      } else if (allowedRoles && user && !allowedRoles.includes(user.role)) {
        if (user.role === 'RECRUITER') navigate('/recruiter/dashboard');
        else if (user.role === 'CANDIDATE') navigate('/candidate/dashboard');
        else navigate('/');
      }
    }
  }, [isAuthenticated, isLoading, navigate, allowedRoles, user]);

  if (isLoading) {
    return (
      <div className="flex h-screen w-screen items-center justify-center bg-background">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!isAuthenticated) return null;
  
  if (allowedRoles && user && !allowedRoles.includes(user.role)) {
    return (
      <div className="flex h-screen w-screen flex-col items-center justify-center bg-background text-foreground text-center">
        <h1 className="text-3xl font-bold mb-4">Access Denied</h1>
        <p className="text-muted-foreground mb-8">You do not have permission to view this page.</p>
      </div>
    );
  }

  return <>{children}</>;
};
