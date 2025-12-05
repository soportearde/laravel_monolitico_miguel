<nav class="navbar navbar-expand-lg bg-white border-bottom py-2">
    <div class="container">

        <a class="navbar-brand fw-bold" href="{{ route('home') }}" style="color:#e4002b;">
            change.org
        </a>

        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav">
            <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse" id="mainNav">

            <ul class="navbar-nav me-auto mb-2 mb-lg-0">
                <li class="nav-item"><a class="nav-link" href="{{ route('petitions.mine') }}">Mis peticiones</a></li>


                <li class="nav-item d-flex align-items-center">
                    <i class="bi bi-search me-1"></i>
                    <a class="nav-link" href="{{ route('petitions.index') }}">Buscar peticiones</a>
                </li>
                <li class="nav-item d-flex align-items-center">
                    <i class="bi bi-search me-1"></i>
                    <a class="nav-link" href="{{ route('petitions.mySignatures') }}">Mis firmas</a>
                </li>

            </ul>


            {{-- ===================== USUARIO LOGUEADO ===================== --}}
            @if(Auth::check())

                <div class="d-flex align-items-center gap-3">


                    <ul class="navbar-nav">
                        <li class="nav-item dropdown user-dropdown">

                            <a class="nav-link dropdown-toggle" href="#" id="UserDropdown"
                               role="button" data-bs-toggle="dropdown" aria-expanded="false">

                                <img class="img-xs rounded-circle"
                                     src="{{ Auth::user()->avatar
                                            ? asset('assets/images/users/' . Auth::user()->avatar)
                                            : asset('assets/foto_perfil.jpg') }}"
                                     style="width:40px; height:40px; object-fit:cover;"
                                     alt="Foto perfil">

                            </a>

                            <ul class="dropdown-menu dropdown-menu-end" aria-labelledby="UserDropdown">

                                <li class="dropdown-header text-center">
                                    <strong>{{ Auth::user()->name }}</strong><br>
                                    <small class="text-muted">{{ Auth::user()->email }}</small>
                                </li>

                                <li><a class="dropdown-item" href="{{ route('profile.edit') }}">Mi perfil</a></li>

                                <li>
                                    <a class="dropdown-item" href="{{ route('logout') }}"
                                       onclick="event.preventDefault(); document.getElementById('logout-form').submit();">
                                        Cerrar sesión
                                    </a>

                                    <form id="logout-form" action="{{ route('logout') }}" method="POST" class="d-none">
                                        @csrf
                                    </form>
                                </li>

                            </ul>
                        </li>
                    </ul>

                </div>

                {{-- ===================== USUARIO NO LOGUEADO ===================== --}}
            @else
                <div class="d-flex align-items-center gap-3">

                    <a href="{{ route('login') }}" class="btn btn-outline-dark rounded-3 px-3">
                        Acceso
                    </a>

                    <a href="{{ route('register') }}" class="btn btn-dark rounded-3 px-3">
                        Regístrate
                    </a>
                </div>
            @endif

        </div>
    </div>
</nav>
