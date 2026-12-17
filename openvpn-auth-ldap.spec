%define _disable_lto 1
%define _disable_rebuild_configure 1

Summary:	OpenVPN plugin for LDAP authentication
Name:		openvpn-auth-ldap
Version:	2.0.4
Release:	1
License:	BSD
Group:		Networking/Other
Url:		https://github.com/threerings/openvpn-auth-ldap
Source0:	https://github.com/threerings/openvpn-auth-ldap/archive/refs/tags/auth-ldap-%{version}.tar.gz#/openvpn-auth-ldap-%{version}.tar.gz
Source1:	openvpn-plugin.h
Patch0:		auth-ldap-2.0.3-tools-CFLAGS.patch
# 2.0.4's GNU runtime probe is syntactically broken and calls objc_lookup_class,
# which current libobjc does not declare. Use the modern runtime API instead.
Patch1:		auth-ldap-2.0.4-gnu-objc.patch
# clang rejects -export-dynamic, so the runtime probe never links.
Patch2:		auth-ldap-2.0.4-export-dynamic.patch
# This is a plugin not linked against a lib, so hardcode the requirement
# since we require the parent configuration and plugin directories
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	libtool-base
BuildRequires:	slibtool
BuildRequires:	make
Buildrequires:	doxygen
# clang does not search gcc-objc's private header directory. The plugin
# uses the GNUstep runtime, whose headers come with pkgconfig(libobjc).
BuildRequires:	pkgconfig(libobjc)
BuildRequires:	re2c
BuildRequires:	pkgconfig(ldap)
BuildRequires:	pkgconfig(openssl)
BuildRequires:	pkgconfig(check)
Requires:	openvpn >= 2.0

%description
The OpenVPN Auth-LDAP Plugin implements username/password authentication via
LDAP for OpenVPN 2.x.

%prep
%setup -qn openvpn-auth-ldap-auth-ldap-%{version}
%autopatch -p1
# Fix plugin path in the included instructions
sed -i 's|^plugin .*|plugin %{_libdir}/openvpn/plugins/openvpn-auth-ldap.so "/etc/openvpn/auth/ldap.conf"|g' README.md
# Install the one required OpenVPN plugin header
install -p -m 0644 %{SOURCE1} .

%build
# .m sources are compiled with $(CC). gcc has no Objective-C frontend
# here, so leave CC as /usr/bin/cc (clang). The configure probe uses OBJC.
export OBJC=clang
# Tag archive ships configure.ac but not configure. %%config_update will not
# regenerate it: there is no Makefile.am, and rebuild is disabled.
autoconf
autoheader
%configure \
	--with-objc-runtime=GNU \
	--libdir=%{_libdir}/openvpn/plugins \
	--with-openvpn="`pwd`"
%make

%install
# Main plugin
mkdir -p %{buildroot}%{_libdir}/openvpn/plugins
%makeinstall_std
# Example config file
install -D -p -m 0600 auth-ldap.conf \
	%{buildroot}%{_sysconfdir}/openvpn/auth/ldap.conf

%files
%doc LICENSE README.md auth-ldap.conf
%dir %{_sysconfdir}/openvpn/auth/
%config(noreplace) %{_sysconfdir}/openvpn/auth/ldap.conf
%{_libdir}/openvpn/plugins/openvpn-auth-ldap.so

